/**
 * Parser Utilities - Updated
 */

export const parser = {
  /**
   * Parse JSON from string or return object if already parsed
   */
  parseJson(input: any): any {
    // If already an object, return as-is
    if (input && typeof input === 'object') {
      return input;
    }

    // If not a string, return null
    if (typeof input !== 'string') {
      return null;
    }

    const text = input.trim();
    if (!text) return null;

    try {
      return JSON.parse(text);
    } catch {
      // Try to extract JSON from markdown code blocks
      const jsonMatch = text.match(/``````/);
      if (jsonMatch) {
        try {
          return JSON.parse(jsonMatch[1]);
        } catch {
          return null;
        }
      }
      return null;
    }
  },

  /**
   * Check if response requires authentication
   */
  requiresAuth(response: any): boolean {
    return response && response.requires_auth === true;
  },

  /**
   * Extract message from response
   */
  extractMessage(response: any): string {
    if (typeof response === 'string') return response;
    if (response?.message) {
      if (typeof response.message === 'object') {
        return JSON.stringify(response.message, null, 2);
      }
      return response.message;
    }
    if (response?.text) return response.text;
    return JSON.stringify(response, null, 2);
  },

  /**
   * Check if response is structured data
   */
  isStructuredData(response: any): boolean {
    return (
      response &&
      typeof response === 'object' &&
      (response.doctors || response.appointments || response.doctor)
    );
  },
};
