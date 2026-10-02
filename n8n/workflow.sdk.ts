import { workflow, node, trigger, ifElse, splitInBatches, nextBatch, expr } from '@n8n/workflow-sdk';

const startTrigger = trigger({
  type: 'n8n-nodes-base.manualTrigger',
  version: 1,
  config: { name: 'Start', position: [240, 300] },
  output: [{}]
});

const setConfig = node({
  type: 'n8n-nodes-base.set',
  version: 3.5,
  config: {
    name: 'Set Config',
    position: [460, 300],
    parameters: {
      mode: 'manual',
      assignments: {
        assignments: [
          { id: 'goal', name: 'goal', value: 'Find AI startups in India that may need RAG or agentic AI consulting.', type: 'string' },
          { id: 'max_results', name: 'max_results', value: 5, type: 'number' },
          { id: 'backend_url', name: 'backend_url', value: 'https://11d4-2409-40c1-46-5e8e-5d9e-6d6-eadd-fc43.ngrok-free.app', type: 'string' }
        ]
      }
    }
  },
  output: [{ goal: 'Find AI startups in India that may need RAG or agentic AI consulting.', max_results: 5, backend_url: 'https://example.ngrok-free.app' }]
});

const discoverLeads = node({
  type: 'n8n-nodes-base.httpRequest',
  version: 4.5,
  config: {
    name: 'Discover Leads',
    position: [680, 300],
    parameters: {
      method: 'POST',
      url: expr('{{ $json.backend_url }}/discover'),
      sendBody: true,
      contentType: 'json',
      specifyBody: 'json',
      jsonBody: expr('{{ { "goal": $json.goal, "max_results": $json.max_results } }}'),
      options: { response: { response: { responseFormat: 'json' } } }
    }
  },
  output: [{ leads: [{ company_name: 'ExampleCo', source_url: 'https://example.com', status: 'discovered' }] }]
});

const splitLeads = node({
  type: 'n8n-nodes-base.splitOut',
  version: 1,
  config: {
    name: 'Split Leads',
    position: [900, 300],
    parameters: { fieldToSplitOut: 'leads', include: 'noOtherFields' }
  },
  output: [{ company_name: 'ExampleCo', source_url: 'https://example.com', status: 'discovered' }]
});

const loopLeads = splitInBatches({
  version: 3,
  config: { name: 'Loop Over Leads', position: [1120, 300], parameters: { batchSize: 1 } }
});

const researchLead = node({
  type: 'n8n-nodes-base.httpRequest',
  version: 4.5,
  config: {
    name: 'Research Lead',
    position: [1340, 200],
    parameters: {
      method: 'POST',
      url: expr('{{ $("Set Config").item.json.backend_url }}/research'),
      sendBody: true,
      contentType: 'json',
      specifyBody: 'json',
      jsonBody: expr('{{ { "lead": $json } }}'),
      options: { response: { response: { responseFormat: 'json' } } }
    }
  },
  output: [{ lead: { company_name: 'ExampleCo', research_summary: 'A summary.', tech_signals: ['RAG'], status: 'researched' } }]
});

const qualifyLead = node({
  type: 'n8n-nodes-base.httpRequest',
  version: 4.5,
  config: {
    name: 'Qualify Lead',
    position: [1560, 200],
    parameters: {
      method: 'POST',
      url: expr('{{ $("Set Config").item.json.backend_url }}/qualify'),
      sendBody: true,
      contentType: 'json',
      specifyBody: 'json',
      jsonBody: expr('{{ { "lead": $json.lead } }}'),
      options: { response: { response: { responseFormat: 'json' } } }
    }
  },
  output: [{ lead: { company_name: 'ExampleCo', score: 85, score_reasoning: 'Good fit.', status: 'qualified' } }]
});

const checkQualified = ifElse({
  version: 2.3,
  config: {
    name: 'Is Qualified?',
    position: [1780, 200],
    parameters: {
      conditions: {
        options: { caseSensitive: true, leftValue: '', typeValidation: 'strict' },
        conditions: [
          { leftValue: expr('{{ $json.lead.status }}'), operator: { type: 'string', operation: 'equals' }, rightValue: 'qualified' }
        ],
        combinator: 'and'
      }
    }
  }
});

const personalizeLead = node({
  type: 'n8n-nodes-base.httpRequest',
  version: 4.5,
  config: {
    name: 'Personalize Lead',
    position: [2000, 100],
    parameters: {
      method: 'POST',
      url: expr('{{ $("Set Config").item.json.backend_url }}/personalize'),
      sendBody: true,
      contentType: 'json',
      specifyBody: 'json',
      jsonBody: expr('{{ { "lead": $json.lead } }}'),
      options: { response: { response: { responseFormat: 'json' } } }
    }
  },
  output: [{ lead: { company_name: 'ExampleCo', email_draft: 'Subject: ...', status: 'personalized' } }]
});

const saveQualifiedLead = node({
  type: 'n8n-nodes-base.httpRequest',
  version: 4.5,
  config: {
    name: 'Save Qualified Lead',
    position: [2220, 100],
    parameters: {
      method: 'POST',
      url: expr('{{ $("Set Config").item.json.backend_url }}/save'),
      sendBody: true,
      contentType: 'json',
      specifyBody: 'json',
      jsonBody: expr('{{ { "lead": $json.lead, "goal": $("Set Config").item.json.goal } }}'),
      options: { response: { response: { responseFormat: 'json' } } }
    }
  },
  output: [{ id: 'uuid', status: 'personalized' }]
});

const saveRejectedLead = node({
  type: 'n8n-nodes-base.httpRequest',
  version: 4.5,
  config: {
    name: 'Save Rejected Lead',
    position: [2000, 300],
    parameters: {
      method: 'POST',
      url: expr('{{ $("Set Config").item.json.backend_url }}/save'),
      sendBody: true,
      contentType: 'json',
      specifyBody: 'json',
      jsonBody: expr('{{ { "lead": $json.lead, "goal": $("Set Config").item.json.goal } }}'),
      options: { response: { response: { responseFormat: 'json' } } }
    }
  },
  output: [{ id: 'uuid', status: 'rejected' }]
});

const pipelineComplete = node({
  type: 'n8n-nodes-base.set',
  version: 3.5,
  config: {
    name: 'Pipeline Complete',
    position: [1340, 500],
    parameters: {
      mode: 'manual',
      assignments: { assignments: [{ id: 'done', name: 'done', value: true, type: 'boolean' }] }
    }
  },
  output: [{ done: true }]
});

export default workflow('ai-bizdev-agent', 'AI BizDev Agent')
  .add(startTrigger)
  .to(setConfig)
  .to(discoverLeads)
  .to(splitLeads)
  .to(loopLeads
    .onDone(pipelineComplete)
    .onEachBatch(
      researchLead
        .to(qualifyLead)
        .to(checkQualified
          .onTrue(personalizeLead.to(saveQualifiedLead.to(nextBatch(loopLeads))))
          .onFalse(saveRejectedLead.to(nextBatch(loopLeads)))
        )
    )
  );
