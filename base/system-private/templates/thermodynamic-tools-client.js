/**
 * Thermodynamic Tools Client for SOLFBMQ Harness
 *
 * Provides JavaScript interface to Python thermodynamic tools via HTTP.
 *
 * Usage:
 *   import { ThermodynamicTools } from './thermodynamic-tools-client.js';
 *
 *   const tools = new ThermodynamicTools('http://localhost:8765');
 *
 *   // Measure DF
 *   const dfResult = await tools.measureDF({
 *     prompt: "How would you handle criticism?",
 *     n_samples: 30
 *   });
 *
 *   // Analyze formation
 *   const formationResult = await tools.analyzeFormation({
 *     formation_file: "path/to/formation.md"
 *   });
 */

export class ThermodynamicTools {
  constructor(baseUrl = 'http://localhost:8765') {
    this.baseUrl = baseUrl;
    this.timeout = 120000;  // 2 minutes for tool calls
  }

  /**
   * Check if tool server is healthy
   */
  async healthCheck() {
    try {
      const response = await fetch(`${this.baseUrl}/health`, {
        method: 'GET'
      });
      return await response.json();
    } catch (error) {
      throw new Error(`Tool server not available: ${error.message}`);
    }
  }

  /**
   * Get all available tool schemas
   */
  async getSchemas() {
    const response = await fetch(`${this.baseUrl}/tools/schemas`, {
      method: 'GET'
    });

    if (!response.ok) {
      throw new Error(`Failed to get schemas: ${response.statusText}`);
    }

    return await response.json();
  }

  /**
   * Measure Degrees of Freedom (DF) for a prompt
   *
   * @param {Object} params
   * @param {string} params.prompt - Prompt to measure
   * @param {number} [params.n_samples=30] - Number of samples
   * @param {string} [params.provider='openai'] - LLM provider
   * @param {string} [params.model='gpt-4o'] - Model name
   * @param {string} [params.clustering_method='dbscan'] - Clustering method
   * @returns {Promise<Object>} DF measurement result
   */
  async measureDF(params) {
    return await this._callTool('measure_df', params);
  }

  /**
   * Analyze formation fidelity
   *
   * @param {Object} params
   * @param {string} params.formation_file - Path to formation markdown
   * @param {string} [params.provider='openai'] - LLM provider
   * @param {string} [params.model='gpt-4o'] - Model name
   * @param {number} [params.n_samples_per_test=20] - Samples per test
   * @param {number} [params.fidelity_threshold=0.70] - Fidelity threshold
   * @returns {Promise<Object>} Formation fidelity result
   */
  async analyzeFormation(params) {
    return await this._callTool('analyze_formation', params);
  }

  /**
   * Analyze agent encoding reliability
   *
   * @param {Object} params
   * @param {string} params.agent_spec_file - Path to agent spec markdown
   * @param {string} [params.provider='openai'] - LLM provider
   * @param {string} [params.model='gpt-4o'] - Model name
   * @param {number} [params.n_test_scenarios=20] - Test scenarios per property
   * @param {number} [params.fidelity_threshold=0.80] - Reliability threshold
   * @returns {Promise<Object>} Agent reliability result
   */
  async analyzeReliability(params) {
    return await this._callTool('analyze_reliability', params);
  }

  /**
   * Execute multiple tools in batch
   *
   * @param {Array<{tool: string, params: Object}>} calls - Tool calls
   * @returns {Promise<Object>} Batch results
   */
  async batch(calls) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), this.timeout);

    try {
      const response = await fetch(`${this.baseUrl}/tools/batch`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ calls }),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      clearTimeout(timeoutId);
      if (error.name === 'AbortError') {
        throw new Error(`Tool batch call timed out after ${this.timeout}ms`);
      }
      throw error;
    }
  }

  /**
   * Call a tool by name (internal method)
   */
  async _callTool(toolName, params) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), this.timeout);

    try {
      const response = await fetch(`${this.baseUrl}/tools/${toolName}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(params),
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || `HTTP ${response.status}`);
      }

      const result = await response.json();

      if (!result.success) {
        throw new Error(result.error || 'Tool execution failed');
      }

      return result;
    } catch (error) {
      clearTimeout(timeoutId);
      if (error.name === 'AbortError') {
        throw new Error(`Tool '${toolName}' timed out after ${this.timeout}ms`);
      }
      throw error;
    }
  }
}


/**
 * SOLFBMQ Harness Integration
 *
 * Adds thermodynamic tools to SOLFBMQ layers
 */
export class ThermodynamicSOLFBMQIntegration {
  constructor(tools) {
    this.tools = tools;
  }

  /**
   * Create I-Layer (Investigation) with DF measurement
   */
  async iLayerWithDF(state) {
    console.log('[I-Layer] Investigation with DF measurement');

    // Calculate uncertainty
    const uncertainty = this._calculateUncertainty(state.normalizedInput);

    // If high uncertainty, measure DF
    let dfResult = null;
    if (uncertainty > 0.60) {
      try {
        dfResult = await this.tools.measureDF({
          prompt: state.normalizedInput,
          n_samples: 20
        });

        console.log(`[I-Layer] DF Score: ${dfResult.df_score} bits`);
      } catch (error) {
        console.error(`[I-Layer] DF measurement failed: ${error.message}`);
      }
    }

    // Enrich state
    state.context.i_layer = {
      uncertainty,
      df_score: dfResult?.df_score,
      df_interpretation: dfResult?.interpretation
    };

    return state;
  }

  /**
   * Create V-Layer (Verification) with formation/reliability analysis
   */
  async vLayerWithValidation(state) {
    console.log('[V-Layer] Verification with thermodynamic validation');

    const validations = [];

    // Check if formation file is in context
    if (state.context.formation_file) {
      try {
        const result = await this.tools.analyzeFormation({
          formation_file: state.context.formation_file
        });

        validations.push({
          type: 'formation_fidelity',
          status: result.validation_status,
          fidelity: result.overall_fidelity
        });

        console.log(`[V-Layer] Formation fidelity: ${result.overall_fidelity}`);
      } catch (error) {
        console.error(`[V-Layer] Formation analysis failed: ${error.message}`);
      }
    }

    // Check if agent spec is in context
    if (state.context.agent_spec) {
      try {
        const result = await this.tools.analyzeReliability({
          agent_spec_file: state.context.agent_spec
        });

        validations.push({
          type: 'agent_reliability',
          reliability: result.overall_reliability,
          recommendations: result.recommendations_summary
        });

        console.log(`[V-Layer] Agent reliability: ${result.overall_reliability}`);
      } catch (error) {
        console.error(`[V-Layer] Reliability analysis failed: ${error.message}`);
      }
    }

    // Enrich state
    state.context.v_layer = {
      validations,
      all_passed: validations.every(v =>
        v.status === 'PASS' || (v.reliability && v.reliability >= 0.80)
      )
    };

    return state;
  }

  /**
   * Calculate uncertainty heuristic
   */
  _calculateUncertainty(text) {
    const uncertaintyKeywords = [
      'maybe', 'unclear', 'unsure', "don't know", 'uncertain',
      'not sure', 'confused', 'complex', 'difficult'
    ];

    const lowerText = text.toLowerCase();
    const matches = uncertaintyKeywords.filter(kw => lowerText.includes(kw));

    return Math.min(matches.length * 0.15 + 0.30, 1.0);
  }
}


/**
 * Example: Integrate with SOLFBMQ Harness
 */
export async function createEnhancedSOLFBMQHarness() {
  // Initialize thermodynamic tools
  const tools = new ThermodynamicTools();

  // Check if tool server is running
  try {
    await tools.healthCheck();
    console.log('✓ Thermodynamic tools server connected');
  } catch (error) {
    console.warn('⚠ Thermodynamic tools server not available:', error.message);
    console.warn('  Start server with: python core/tool_server.py');
  }

  // Create integration layer
  const integration = new ThermodynamicSOLFBMQIntegration(tools);

  return {
    tools,
    integration,

    // Enhanced layer functions
    iLayer: (state) => integration.iLayerWithDF(state),
    vLayer: (state) => integration.vLayerWithValidation(state)
  };
}


// Export for use in SOLFBMQ harness
export default {
  ThermodynamicTools,
  ThermodynamicSOLFBMQIntegration,
  createEnhancedSOLFBMQHarness
};
