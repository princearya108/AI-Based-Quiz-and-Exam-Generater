import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import toast from 'react-hot-toast';
import { 
  Upload, 
  FileText, 
  Image, 
  File, 
  X, 
  Loader2, 
  Brain,
  ChevronRight,
  AlertCircle
} from 'lucide-react';
import { uploadFile, generateQuestions } from '../services/api';

const GeneratorPage = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState(1); // 1: Upload, 2: Processing, 3: Complete
  const [file, setFile] = useState(null);
  const [textInput, setTextInput] = useState('');
  const [extractedText, setExtractedText] = useState('');
  const [loading, setLoading] = useState(false);
  const [processingStep, setProcessingStep] = useState('');

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'text/plain': ['.txt'],
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/vnd.openxmlformats-officedocument.presentationml.presentation': ['.pptx'],
      'image/*': ['.png', '.jpg', '.jpeg', '.gif']
    },
    maxFiles: 1,
    maxSize: 16 * 1024 * 1024, // 16MB
    onDrop: (acceptedFiles, rejectedFiles) => {
      if (rejectedFiles.length > 0) {
        toast.error('File not supported or too large (max 16MB)');
        return;
      }
      
      if (acceptedFiles.length > 0) {
        setFile(acceptedFiles[0]);
        toast.success('File uploaded successfully');
      }
    }
  });

  const getFileIcon = (fileName) => {
    if (!fileName) return File;
    
    const extension = fileName.split('.').pop().toLowerCase();
    
    if (['jpg', 'jpeg', 'png', 'gif'].includes(extension)) {
      return Image;
    }
    return FileText;
  };

  const handleUpload = async () => {
    if (!file && !textInput.trim()) {
      toast.error('Please upload a file or enter text');
      return;
    }

    setLoading(true);
    setStep(2);
    setProcessingStep('Uploading and extracting text...');

    try {
      const formData = new FormData();
      if (file) {
        formData.append('file', file);
      }
      if (textInput.trim()) {
        formData.append('text', textInput);
      }

      const uploadResponse = await uploadFile(formData);
      setExtractedText(uploadResponse.data.extracted_text);
      
      setProcessingStep('Expanding content with AI...');
      await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate processing time

      setProcessingStep('Generating questions...');
      const questionsResponse = await generateQuestions({
        text: uploadResponse.data.extracted_text
      });

      // Store results in localStorage for the results page
      localStorage.setItem('quizResults', JSON.stringify(questionsResponse.data));
      
      setStep(3);
      toast.success('Questions generated successfully!');
      
      // Navigate to results after a short delay
      setTimeout(() => {
        navigate('/results');
      }, 1500);

    } catch (error) {
      console.error('Error:', error);
      toast.error(error.response?.data?.error || 'Failed to generate questions');
      setStep(1);
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFile(null);
    setTextInput('');
    setExtractedText('');
    setStep(1);
    setProcessingStep('');
  };

  if (step === 2) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="max-w-md w-full">
          <div className="card text-center">
            <div className="card-body space-y-6">
              <div className="bg-blue-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto">
                <Brain className="h-8 w-8 text-blue-600 animate-pulse" />
              </div>
              
              <div>
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  Processing Your Content
                </h2>
                <p className="text-gray-600">
                  {processingStep}
                </p>
              </div>

              <div className="flex items-center justify-center">
                <Loader2 className="h-6 w-6 text-blue-600 animate-spin" />
              </div>

              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm text-gray-600">
                  This may take a few moments while our AI analyzes your content
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (step === 3) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="max-w-md w-full">
          <div className="card text-center">
            <div className="card-body space-y-6">
              <div className="bg-green-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto">
                <Brain className="h-8 w-8 text-green-600" />
              </div>
              
              <div>
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  Questions Generated!
                </h2>
                <p className="text-gray-600">
                  Your exam paper is ready for review
                </p>
              </div>

              <div className="text-sm text-gray-500">
                Redirecting to results...
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            Generate Quiz Questions
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Upload your study material or paste text to generate comprehensive exam questions
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* File Upload Section */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                <Upload className="h-5 w-5 mr-2 text-blue-600" />
                Upload File
              </h2>
            </div>
            <div className="card-body">
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
                  isDragActive
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-gray-300 hover:border-gray-400'
                }`}
              >
                <input {...getInputProps()} />
                <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600 mb-2">
                  {isDragActive
                    ? 'Drop your file here'
                    : 'Drag & drop a file here, or click to select'}
                </p>
                <p className="text-sm text-gray-500">
                  Supports: PDF, DOCX, PPTX, TXT, Images (max 16MB)
                </p>
              </div>

              {file && (
                <div className="mt-4 p-3 bg-gray-50 rounded-lg flex items-center justify-between">
                  <div className="flex items-center">
                    {React.createElement(getFileIcon(file.name), {
                      className: 'h-5 w-5 text-gray-600 mr-2'
                    })}
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {file.name}
                      </p>
                      <p className="text-xs text-gray-500">
                        {(file.size / 1024 / 1024).toFixed(2)} MB
                      </p>
                    </div>
                  </div>
                  <button
                    onClick={() => setFile(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Text Input Section */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                <FileText className="h-5 w-5 mr-2 text-blue-600" />
                Text Input
              </h2>
            </div>
            <div className="card-body">
              <textarea
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                placeholder="Paste your study material here..."
                rows={12}
                className="input resize-none"
              />
              <p className="text-sm text-gray-500 mt-2">
                Enter the content you want to generate questions from
              </p>
            </div>
          </div>
        </div>

        {/* Instructions */}
        <div className="card mt-8">
          <div className="card-body">
            <div className="flex items-start space-x-3">
              <AlertCircle className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
              <div>
                <h3 className="font-medium text-gray-900 mb-1">
                  How it works:
                </h3>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• Upload a file OR paste text (you can use both)</li>
                  <li>• AI will extract and enhance the content</li>
                  <li>• Questions will be generated automatically</li>
                  <li>• Download your formatted exam paper with answer key</li>
                </ul>
              </div>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center mt-8">
          <button
            onClick={handleUpload}
            disabled={loading || (!file && !textInput.trim())}
            className="btn-primary btn-lg group min-w-[200px]"
          >
            {loading ? (
              <>
                <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                Generate Questions
                <ChevronRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
              </>
            )}
          </button>
          
          <button
            onClick={resetForm}
            className="btn-secondary btn-lg min-w-[200px]"
          >
            Reset
          </button>
        </div>

        {/* Expected Output Info */}
        <div className="mt-12 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-6">
          <h3 className="font-semibold text-gray-900 mb-3">
            What you'll get:
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">10</div>
              <div className="text-sm text-gray-600">MCQ Questions</div>
              <div className="text-xs text-gray-500">2 marks each = 20 marks</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">5</div>
              <div className="text-sm text-gray-600">Short Questions</div>
              <div className="text-xs text-gray-500">4 marks each = 20 marks</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">5</div>
              <div className="text-sm text-gray-600">Long Questions</div>
              <div className="text-xs text-gray-500">12 marks each = 60 marks</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default GeneratorPage;
