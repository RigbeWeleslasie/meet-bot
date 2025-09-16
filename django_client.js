const axios = require('axios');
const config = require('./config');

module.exports = {
  // Send transcript to Django
  sendTranscript: async (interviewId, transcriptText) => {
    try {
      const payload = {
        interview_id: interviewId,
        transcript_text: transcriptText
      };
      
      const res = await axios.post(`${config.DJANGO_API_URL}/api/save-transcript/`, payload, { 
        timeout: 10000 
      });
      
      if (res.status >= 200 && res.status < 300) {
        console.log("Transcript saved to backend:", transcriptText.slice(0, 80));
        return res.data;
      } else {
        console.warn("Non-OK from Django:", res.status, res.data);
        return null;
      }
    } catch (err) {
      console.error("Error sending transcript to Django:", err.message);
      return null;
    }
  },
  
  // Generate follow-up questions using Gemini
  generateFollowUpQuestions: async (interviewId, transcriptText) => {
    try {
      const payload = {
        interview_id: interviewId,
        transcript_text: transcriptText
      };
      
      const res = await axios.post(`${config.DJANGO_API_URL}/api/generate-questions/`, payload, { 
        timeout: 30000 
      });
      
      if (res.status >= 200 && res.status < 300) {
        console.log("Follow-up questions generated:", res.data.questions);
        return res.data;
      } else {
        console.warn("Non-OK from Django for questions:", res.status, res.data);
        return null;
      }
    } catch (err) {
      console.error("Error generating questions:", err.message);
      return null;
    }
  },
  
  // Get follow-up questions
  getFollowUpQuestions: async (interviewId) => {
    try {
      const res = await axios.get(`${config.DJANGO_API_URL}/api/follow-up-questions/${interviewId}/`, { 
        timeout: 10000 
      });
      
      if (res.status >= 200 && res.status < 300) {
        return res.data;
      } else {
        console.warn("Non-OK from Django for getting questions:", res.status, res.data);
        return null;
      }
    } catch (err) {
      console.error("Error getting questions:", err.message);
      return null;
    }
  }
};