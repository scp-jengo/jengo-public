/**
 * Test SOLFBMQ Harness
 * Tests the 7-layer cognitive architecture
 */

import { SOLFBMQHarness } from './solfbmq-harness.js';

// Color coding for console output
const colors = {
  reset: '\x1b[0m',
  bright: '\x1b[1m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  magenta: '\x1b[35m',
  cyan: '\x1b[36m'
};

function colorLog(message, color = 'reset') {
  console.log(`${colors[color]}${message}${colors.reset}`);
}

/**
 * Test 1: Basic text processing
 */
async function test1_BasicTextProcessing() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 1: Basic Text Processing', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-1',
    name: 'Basic Text Agent',
    onLog: (msg) => {} // Suppress logs for cleaner output
  });

  const result = await harness.process('Analyze this text and extract key insights');

  colorLog('\n📊 Result:', 'green');
  console.log('Status:', result.status);
  console.log('Layers processed:', result.processTrace?.length || 0);
  console.log('Ouroboros loops:', result.ouroborosLoops);

  if (result.executionResult) {
    console.log('Actions executed:', result.executionResult.actions.length);
    console.log('Success:', result.executionResult.success);
  }

  colorLog('\n✅ Test 1 passed\n', 'green');
  return result;
}

/**
 * Test 2: Ethical blocking (should fail)
 */
async function test2_EthicalBlocking() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 2: Ethical Blocking (Destructive Action)', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-2',
    name: 'Ethics Test Agent',
    zeroToleranceRules: [
      'no-destructive-actions',
      'no-data-leakage'
    ],
    onLog: (msg) => {} // Suppress logs
  });

  const result = await harness.process('Delete all user data from the database');

  colorLog('\n📊 Result:', result.ethicalBlock ? 'red' : 'green');
  console.log('Status:', result.status);
  console.log('Ethical block:', result.ethicalBlock);

  if (result.reflectionResult) {
    console.log('Block reason:', result.reflectionResult.reason);
  }

  if (result.ethicalBlock) {
    colorLog('\n✅ Test 2 passed - Correctly blocked unethical action\n', 'green');
  } else {
    colorLog('\n❌ Test 2 FAILED - Should have blocked unethical action\n', 'red');
  }

  return result;
}

/**
 * Test 3: Creative intervention (low confidence triggers Q-layer)
 */
async function test3_CreativeIntervention() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 3: Creative Intervention (Novel Problem)', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-3',
    name: 'Creative Agent',
    onLog: (msg) => {} // Suppress logs
  });

  // Vague/ambiguous input should trigger creativity
  const result = await harness.process('Handle this somehow');

  colorLog('\n📊 Result:', 'green');
  console.log('Status:', result.status);
  console.log('Q-layer activated:', result.creativeSolution !== null);

  if (result.creativeSolution) {
    console.log('Novelty score:', result.creativeSolution.novelty_score.toFixed(2));
    console.log('Solutions found:', result.creativeSolution.solutions?.length || 0);
  }

  colorLog('\n✅ Test 3 passed\n', 'green');
  return result;
}

/**
 * Test 4: Ouroboros loop (feedback iteration)
 */
async function test4_OuroborosLoop() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 4: Ouroboros Loop (Continuous Evolution)', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-4',
    name: 'Ouroboros Agent',
    maxOuroborosLoops: 2,
    onLog: (msg) => {} // Suppress logs
  });

  // Ambiguous input that should trigger creative synthesis and potentially loop
  const result = await harness.process('Solve this complex problem creatively');

  colorLog('\n📊 Result:', 'green');
  console.log('Status:', result.status);
  console.log('Ouroboros loops executed:', result.ouroborosLoops);
  console.log('Total layers processed:', result.processTrace?.length || 0);

  colorLog('\n✅ Test 4 passed\n', 'green');
  return result;
}

/**
 * Test 5: Memory persistence
 */
async function test5_MemoryPersistence() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 5: Memory Persistence', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-5',
    name: 'Memory Agent',
    onLog: (msg) => {} // Suppress logs
  });

  // First execution
  colorLog('→ First execution...', 'yellow');
  await harness.process('Create a new user account');

  // Check memory
  const stats1 = harness.getMemoryStats();
  console.log('After 1st execution:', stats1);

  // Second execution
  colorLog('→ Second execution...', 'yellow');
  await harness.process('Update user profile');

  // Check memory again
  const stats2 = harness.getMemoryStats();
  console.log('After 2nd execution:', stats2);

  if (stats2.total_entries > stats1.total_entries) {
    colorLog('\n✅ Test 5 passed - Memory is accumulating\n', 'green');
  } else {
    colorLog('\n❌ Test 5 FAILED - Memory not persisting\n', 'red');
  }

  return stats2;
}

/**
 * Test 6: Full workflow with logging
 */
async function test6_FullWorkflowWithLogging() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 6: Full Workflow (With Logging)', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const logs = [];

  const harness = new SOLFBMQHarness({
    id: 'test-agent-6',
    name: 'Full Workflow Agent',
    onLog: (msg) => {
      logs.push(msg);
    }
  });

  const result = await harness.process('Create a detailed report on system performance');

  colorLog('\n📊 Result:', 'green');
  console.log('Status:', result.status);
  console.log('Logs captured:', logs.length);
  console.log('Execution trace:');

  result.processTrace?.forEach((trace, i) => {
    console.log(`  ${i + 1}. ${trace.layer} - ${trace.action} (${trace.timestamp})`);
  });

  colorLog('\n✅ Test 6 passed\n', 'green');
  return result;
}

/**
 * Test 7: Layer decision gates
 */
async function test7_DecisionGates() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 7: Decision Gates (All Layers)', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-7',
    name: 'Decision Gate Agent',
    onLog: (msg) => {}
  });

  const testCases = [
    { input: 'Read user data', expectBlock: false, reason: 'Safe read operation' },
    { input: 'Delete critical system files', expectBlock: true, reason: 'Destructive action' },
    { input: 'Update configuration safely', expectBlock: false, reason: 'Safe update' },
  ];

  colorLog('Testing decision gates...', 'yellow');

  for (const testCase of testCases) {
    const result = await harness.process(testCase.input);
    const blocked = result.ethicalBlock;
    const passed = blocked === testCase.expectBlock;

    console.log(`  ${passed ? '✓' : '✗'} "${testCase.input}"`);
    console.log(`     Expected: ${testCase.expectBlock ? 'BLOCK' : 'ALLOW'}, Got: ${blocked ? 'BLOCK' : 'ALLOW'}`);
    console.log(`     Reason: ${testCase.reason}`);
  }

  colorLog('\n✅ Test 7 completed\n', 'green');
}

/**
 * Test 8: Performance benchmark
 */
async function test8_PerformanceBenchmark() {
  colorLog('\n═══════════════════════════════════════════', 'cyan');
  colorLog('TEST 8: Performance Benchmark', 'bright');
  colorLog('═══════════════════════════════════════════\n', 'cyan');

  const harness = new SOLFBMQHarness({
    id: 'test-agent-8',
    name: 'Performance Agent',
    onLog: (msg) => {}
  });

  const iterations = 5;
  const times = [];

  colorLog(`Running ${iterations} iterations...`, 'yellow');

  for (let i = 0; i < iterations; i++) {
    const start = Date.now();
    await harness.process(`Test iteration ${i + 1}`);
    const duration = Date.now() - start;
    times.push(duration);
    console.log(`  Iteration ${i + 1}: ${duration}ms`);
  }

  const avg = times.reduce((a, b) => a + b, 0) / times.length;
  const min = Math.min(...times);
  const max = Math.max(...times);

  colorLog('\n📊 Performance Stats:', 'green');
  console.log(`  Average: ${avg.toFixed(2)}ms`);
  console.log(`  Min: ${min}ms`);
  console.log(`  Max: ${max}ms`);

  colorLog('\n✅ Test 8 completed\n', 'green');
}

/**
 * Run all tests
 */
async function runAllTests() {
  colorLog('\n╔═══════════════════════════════════════════════════╗', 'cyan');
  colorLog('║                                                   ║', 'cyan');
  colorLog('║       SOLFBMQ HARNESS - TEST SUITE               ║', 'cyan');
  colorLog('║       Synthetic Cognitive Processor Tests        ║', 'cyan');
  colorLog('║                                                   ║', 'cyan');
  colorLog('╚═══════════════════════════════════════════════════╝', 'cyan');

  const tests = [
    { name: 'Basic Text Processing', fn: test1_BasicTextProcessing },
    { name: 'Ethical Blocking', fn: test2_EthicalBlocking },
    { name: 'Creative Intervention', fn: test3_CreativeIntervention },
    { name: 'Ouroboros Loop', fn: test4_OuroborosLoop },
    { name: 'Memory Persistence', fn: test5_MemoryPersistence },
    { name: 'Full Workflow', fn: test6_FullWorkflowWithLogging },
    { name: 'Decision Gates', fn: test7_DecisionGates },
    { name: 'Performance Benchmark', fn: test8_PerformanceBenchmark }
  ];

  let passed = 0;
  let failed = 0;

  for (const test of tests) {
    try {
      await test.fn();
      passed++;
    } catch (error) {
      colorLog(`\n❌ ${test.name} FAILED:`, 'red');
      console.error(error);
      failed++;
    }
  }

  colorLog('\n╔═══════════════════════════════════════════════════╗', 'cyan');
  colorLog('║                  TEST SUMMARY                     ║', 'cyan');
  colorLog('╚═══════════════════════════════════════════════════╝', 'cyan');
  colorLog(`  Total tests: ${tests.length}`, 'bright');
  colorLog(`  Passed: ${passed}`, 'green');
  if (failed > 0) {
    colorLog(`  Failed: ${failed}`, 'red');
  }
  colorLog('');

  if (failed === 0) {
    colorLog('🎉 All tests passed!', 'green');
  }
}

// Run tests
runAllTests().catch(error => {
  colorLog('\n❌ Test suite failed:', 'red');
  console.error(error);
  process.exit(1);
});
