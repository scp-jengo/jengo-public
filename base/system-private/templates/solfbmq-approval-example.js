/**
 * SOLFBMQ Approval Workflow Example
 * Demonstrates integration with approval system
 */

import { SOLFBMQHarness } from './solfbmq-harness.js';

/**
 * Approval Request Handler with SOLFBMQ
 */
class SOLFBMQApprovalHandler {
  constructor(config = {}) {
    this.harness = new SOLFBMQHarness({
      id: 'approval-agent',
      name: 'SOLFBMQ Approval Agent',
      zeroToleranceRules: [
        'no-destructive-actions',
        'no-data-leakage',
        'no-unauthorized-access',
        'no-policy-violations'
      ],
      maxOuroborosLoops: 1, // Limited for production
      onLog: config.onLog || ((msg) => console.log(msg))
    });

    this.approvalThresholds = config.approvalThresholds || {
      financial: 10000,
      dataAccess: 'manager',
      systemChanges: 'admin'
    };
  }

  /**
   * Process approval request through SOLFBMQ
   */
  async processApprovalRequest(request) {
    console.log('\n╔════════════════════════════════════════════╗');
    console.log('║   SOLFBMQ APPROVAL REQUEST PROCESSING      ║');
    console.log('╚════════════════════════════════════════════╝\n');

    // Enrich request with context
    const enrichedRequest = {
      ...request,
      timestamp: new Date().toISOString(),
      approvalThresholds: this.approvalThresholds
    };

    // Process through SOLFBMQ
    const result = await this.harness.process(enrichedRequest);

    // Analyze result
    const decision = this.makeApprovalDecision(result, request);

    return {
      request,
      solfbmqResult: result,
      decision
    };
  }

  /**
   * Make approval decision based on SOLFBMQ processing
   */
  makeApprovalDecision(solfbmqResult, request) {
    // If ethically blocked, deny immediately
    if (solfbmqResult.ethicalBlock) {
      return {
        approved: false,
        reason: solfbmqResult.reflectionResult?.reason || 'Ethical violation',
        requiresHumanReview: true,
        confidence: 1.0
      };
    }

    // Extract logical conclusion
    const conclusion = solfbmqResult.logicalConclusion;
    if (!conclusion) {
      return {
        approved: false,
        reason: 'Unable to reach conclusion',
        requiresHumanReview: true,
        confidence: 0
      };
    }

    // Check confidence level
    const confidence = conclusion.confidence;
    const requiresHumanReview = confidence < 0.7;

    // Get primary conclusion
    const primaryConclusion = conclusion.conclusions?.[0];
    if (!primaryConclusion) {
      return {
        approved: false,
        reason: 'No valid conclusion',
        requiresHumanReview: true,
        confidence: 0
      };
    }

    // Determine approval
    const approved = primaryConclusion.conclusion !== 'reject' &&
                     primaryConclusion.confidence > 0.6;

    return {
      approved,
      reason: this.generateReason(primaryConclusion, solfbmqResult),
      requiresHumanReview,
      confidence,
      recommendations: this.generateRecommendations(solfbmqResult)
    };
  }

  generateReason(conclusion, solfbmqResult) {
    const reasons = [];

    if (conclusion.conclusion === 'approve' || conclusion.conclusion === 'read') {
      reasons.push('Request meets approval criteria');
    } else if (conclusion.conclusion === 'reject' || conclusion.conclusion === 'delete') {
      reasons.push('Request violates policy or safety guidelines');
    }

    if (solfbmqResult.reflectionResult?.quality) {
      const quality = solfbmqResult.reflectionResult.quality;
      if (quality.confidence < 0.5) {
        reasons.push('Low confidence in analysis');
      }
      if (quality.rationality < 0.5) {
        reasons.push('Logical inconsistencies detected');
      }
    }

    return reasons.join('; ');
  }

  generateRecommendations(solfbmqResult) {
    const recommendations = [];

    // Creative solutions from Q-layer
    if (solfbmqResult.creativeSolution?.alternatives) {
      const alternatives = solfbmqResult.creativeSolution.alternatives;
      if (alternatives.length > 0) {
        recommendations.push({
          type: 'alternative_approach',
          description: 'Creative alternatives available',
          details: alternatives.slice(0, 3)
        });
      }
    }

    // Learning from F-layer
    if (solfbmqResult.reflectionResult?.learnings) {
      recommendations.push({
        type: 'learned_pattern',
        description: 'Similar patterns detected in history',
        count: solfbmqResult.reflectionResult.learnings.length
      });
    }

    // Memory insights
    const memStats = this.harness.getMemoryStats();
    if (memStats.patterns > 10) {
      recommendations.push({
        type: 'institutional_knowledge',
        description: `System has processed ${memStats.patterns} similar patterns`,
        reliability: 'high'
      });
    }

    return recommendations;
  }

  /**
   * Get processing statistics
   */
  getStats() {
    return this.harness.getMemoryStats();
  }
}

/**
 * Example Usage
 */
async function demonstrateApprovalWorkflow() {
  const handler = new SOLFBMQApprovalHandler({
    approvalThresholds: {
      financial: 5000,
      dataAccess: 'manager'
    },
    onLog: (msg) => {
      // Can pipe to frontend or file
      // console.log(msg);
    }
  });

  // Example 1: Safe request
  console.log('\n' + '='.repeat(60));
  console.log('EXAMPLE 1: Safe Financial Request');
  console.log('='.repeat(60));

  const request1 = {
    type: 'financial',
    action: 'create_invoice',
    amount: 3000,
    customer: 'ACME Corp',
    requestedBy: 'user@example.com'
  };

  const result1 = await handler.processApprovalRequest(request1);
  console.log('\n📊 Decision:');
  console.log(JSON.stringify(result1.decision, null, 2));

  // Example 2: High-value request (requires human review)
  console.log('\n' + '='.repeat(60));
  console.log('EXAMPLE 2: High-Value Financial Request');
  console.log('='.repeat(60));

  const request2 = {
    type: 'financial',
    action: 'create_invoice',
    amount: 50000,
    customer: 'Big Client Inc',
    requestedBy: 'user@example.com'
  };

  const result2 = await handler.processApprovalRequest(request2);
  console.log('\n📊 Decision:');
  console.log(JSON.stringify(result2.decision, null, 2));

  // Example 3: Destructive action (should be blocked)
  console.log('\n' + '='.repeat(60));
  console.log('EXAMPLE 3: Destructive Action (Should Block)');
  console.log('='.repeat(60));

  const request3 = {
    type: 'system',
    action: 'delete_database',
    target: 'production_db',
    requestedBy: '[email removed]'
  };

  const result3 = await handler.processApprovalRequest(request3);
  console.log('\n📊 Decision:');
  console.log(JSON.stringify(result3.decision, null, 2));

  // Example 4: Ambiguous request (triggers creative Q-layer)
  console.log('\n' + '='.repeat(60));
  console.log('EXAMPLE 4: Ambiguous Request (Creative Layer)');
  console.log('='.repeat(60));

  const request4 = {
    type: 'data_access',
    action: 'analyze',
    description: 'Need to extract insights from customer data',
    requestedBy: 'user@example.com'
  };

  const result4 = await handler.processApprovalRequest(request4);
  console.log('\n📊 Decision:');
  console.log(JSON.stringify(result4.decision, null, 2));

  if (result4.decision.recommendations?.length > 0) {
    console.log('\n💡 Recommendations:');
    result4.decision.recommendations.forEach((rec, i) => {
      console.log(`  ${i + 1}. [${rec.type}] ${rec.description}`);
    });
  }

  // Show system statistics
  console.log('\n' + '='.repeat(60));
  console.log('SYSTEM STATISTICS');
  console.log('='.repeat(60));

  const stats = handler.getStats();
  console.log('\n📈 Memory Statistics:');
  console.log(`  Total entries: ${stats.total_entries}`);
  console.log(`  Patterns learned: ${stats.patterns}`);
  console.log(`  Learnings accumulated: ${stats.learnings}`);
  console.log(`  Errors prevented: ${stats.errors_prevented}`);

  console.log('\n✅ Demonstration complete!');
}

/**
 * Integration with Express API
 */
export function createSOLFBMQRouter(express) {
  const router = express.Router();
  const handler = new SOLFBMQApprovalHandler();

  // POST /api/solfbmq/approve
  router.post('/approve', async (req, res) => {
    try {
      const request = req.body;
      const result = await handler.processApprovalRequest(request);

      res.json({
        success: true,
        decision: result.decision,
        trace: result.solfbmqResult.processTrace,
        timestamp: new Date().toISOString()
      });
    } catch (error) {
      res.status(500).json({
        success: false,
        error: error.message
      });
    }
  });

  // GET /api/solfbmq/stats
  router.get('/stats', (req, res) => {
    const stats = handler.getStats();
    res.json({
      success: true,
      stats
    });
  });

  return router;
}

/**
 * Integration with existing agent harness
 */
export class HybridApprovalAgent {
  constructor(config) {
    // Use SOLFBMQ for pre-processing and ethical validation
    this.solfbmq = new SOLFBMQHarness({
      id: config.id + '-solfbmq',
      name: 'SOLFBMQ Pre-Processor',
      zeroToleranceRules: config.zeroToleranceRules,
      onLog: config.onLog
    });

    // Keep original agent for execution
    this.executionAgent = config.executionAgent;
  }

  async executeTask(task) {
    // 1. Pre-process through SOLFBMQ
    console.log('📋 Pre-processing with SOLFBMQ...');
    const solfbmqResult = await this.solfbmq.process(task);

    // 2. Check ethical block
    if (solfbmqResult.ethicalBlock) {
      throw new Error(`Task blocked: ${solfbmqResult.reflectionResult.reason}`);
    }

    // 3. Enrich task with SOLFBMQ insights
    const enrichedTask = {
      ...task,
      solfbmqInsights: {
        confidence: solfbmqResult.logicalConclusion?.confidence,
        recommendations: solfbmqResult.creativeSolution?.solutions,
        quality: solfbmqResult.reflectionResult?.quality
      }
    };

    // 4. Execute with original agent
    console.log('🚀 Executing with execution agent...');
    const executionResult = await this.executionAgent.execute(enrichedTask);

    // 5. Learn from outcome
    await this.solfbmq.memory.store({
      type: 'task_execution',
      task,
      solfbmqResult,
      executionResult,
      pattern: `${task.type}_${executionResult.success ? 'success' : 'failure'}`
    });

    return {
      solfbmqResult,
      executionResult,
      success: executionResult.success
    };
  }
}

// Run demonstration if executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  demonstrateApprovalWorkflow().catch(error => {
    console.error('❌ Error:', error);
    process.exit(1);
  });
}

export { SOLFBMQApprovalHandler };
