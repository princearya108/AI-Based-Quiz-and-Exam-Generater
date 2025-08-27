import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:5000',
  timeout: 300000, // 5 minutes timeout for file processing
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method.toUpperCase()} request to ${config.url}`);
    return config;
  },
  (error) => {
    console.error('Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`Response from ${response.config.url}:`, response.status);
    return response;
  },
  (error) => {
    console.error('Response error:', error);
    
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.error || error.response.data?.message || 'Server error';
      console.error(`Server error (${error.response.status}):`, message);
    } else if (error.request) {
      // Request was made but no response received
      console.error('Network error: No response from server');
    } else {
      // Something else happened
      console.error('Request setup error:', error.message);
    }
    
    return Promise.reject(error);
  }
);

// API endpoints

/**
 * Check if the API server is running
 */
export const healthCheck = () => {
  return api.get('/');
};

/**
 * Upload file and extract text
 * @param {FormData} formData - Form data containing file and/or text
 */
export const uploadFile = (formData) => {
  return api.post('/api/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    timeout: 120000, // 2 minutes for file upload
  });
};

/**
 * Generate questions from extracted text
 * @param {Object} data - Object containing text and options
 */
export const generateQuestions = (data) => {
  return api.post('/api/generate-questions', data, {
    timeout: 240000, // 4 minutes for question generation
  });
};

/**
 * Export generated questions as exam paper
 * @param {Object} data - Object containing questions data
 */
export const exportPaper = (data) => {
  return api.post('/api/export-paper', data, {
    responseType: 'text',
    timeout: 60000, // 1 minute for export
  });
};

/**
 * Get available topics for topic-based quiz generation
 */
export const getTopics = () => {
  return api.get('/api/topics');
};

/**
 * Get detailed information about a specific topic
 * @param {string} topicId - ID of the topic
 */
export const getTopicDetails = (topicId) => {
  return api.get(`/api/topics/${topicId}`);
};

/**
 * Search topics based on query
 * @param {Object} data - Object containing search query
 */
export const searchTopics = (data) => {
  return api.post('/api/topics/search', data);
};

/**
 * Generate questions based on selected topic and subtopics
 * @param {Object} data - Object containing topic_id and subtopics
 */
export const generateTopicQuestions = (data) => {
  return api.post('/api/generate-topic-questions', data, {
    timeout: 240000, // 4 minutes for question generation
  });
};

// Utility functions

/**
 * Format file size in human readable format
 * @param {number} bytes - File size in bytes
 */
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

/**
 * Check if file type is supported
 * @param {string} filename - Name of the file
 */
export const isSupportedFileType = (filename) => {
  if (!filename) return false;
  
  const supportedExtensions = ['.txt', '.pdf', '.docx', '.pptx', '.png', '.jpg', '.jpeg', '.gif'];
  const extension = filename.toLowerCase().split('.').pop();
  
  return supportedExtensions.includes(`.${extension}`);
};

/**
 * Validate file size
 * @param {File} file - File object
 * @param {number} maxSizeMB - Maximum size in MB (default: 16)
 */
export const validateFileSize = (file, maxSizeMB = 16) => {
  const maxSizeBytes = maxSizeMB * 1024 * 1024;
  return file.size <= maxSizeBytes;
};

/**
 * Get file type category
 * @param {string} filename - Name of the file
 */
export const getFileCategory = (filename) => {
  if (!filename) return 'unknown';
  
  const extension = filename.toLowerCase().split('.').pop();
  
  const categories = {
    image: ['png', 'jpg', 'jpeg', 'gif', 'bmp'],
    document: ['pdf', 'docx', 'pptx'],
    text: ['txt']
  };
  
  for (const [category, extensions] of Object.entries(categories)) {
    if (extensions.includes(extension)) {
      return category;
    }
  }
  
  return 'unknown';
};

/**
 * Create a download link for data
 * @param {string} data - Data to download
 * @param {string} filename - Name of the file
 * @param {string} mimeType - MIME type of the file
 */
export const downloadFile = (data, filename, mimeType = 'text/plain') => {
  const blob = new Blob([data], { type: mimeType });
  const url = window.URL.createObjectURL(blob);
  
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  
  window.URL.revokeObjectURL(url);
};

/**
 * Estimate processing time based on content length
 * @param {string} text - Text content
 * @param {boolean} hasFile - Whether a file was uploaded
 */
export const estimateProcessingTime = (text, hasFile = false) => {
  let baseTime = 30; // Base 30 seconds
  
  if (hasFile) {
    baseTime += 20; // Additional 20 seconds for file processing
  }
  
  const textLength = text ? text.length : 0;
  const additionalTime = Math.floor(textLength / 1000) * 5; // 5 seconds per 1000 characters
  
  return Math.min(baseTime + additionalTime, 120); // Cap at 2 minutes
};

export default api;
