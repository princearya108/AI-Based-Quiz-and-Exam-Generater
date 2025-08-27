import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { 
  Download, 
  Eye, 
  EyeOff, 
  RotateCcw, 
  CheckCircle, 
  Clock,
  Target,
  FileText,
  ArrowLeft
} from 'lucide-react';
import { exportPaper } from '../services/api';

const ResultsPage = () => {
  const navigate = useNavigate();
  const [results, setResults] = useState(null);
  const [showAnswers, setShowAnswers] = useState(false);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    const savedResults = localStorage.getItem('quizResults');
    if (!savedResults) {
      toast.error('No quiz results found. Please generate questions first.');
      navigate('/generate');
      return;
    }
    
    try {
      setResults(JSON.parse(savedResults));
    } catch (error) {
      toast.error('Invalid results data');
      navigate('/generate');
    }
  }, [navigate]);

  const handleDownload = async () => {
    if (!results) return;
    
    setDownloading(true);
    try {
      const response = await exportPaper({ questions: results.questions });
      
      // Create blob and download
      const blob = new Blob([response.data], { type: 'text/plain' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `exam_paper_${new Date().getTime()}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      
      toast.success('Exam paper downloaded successfully!');
    } catch (error) {
      toast.error('Failed to download exam paper');
    } finally {
      setDownloading(false);
    }
  };

  const handleGenerateNew = () => {
    localStorage.removeItem('quizResults');
    navigate('/generate');
  };

  if (!results) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading results...</p>
        </div>
      </div>
    );
  }

  const { questions, marks_distribution } = results;

  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <button
              onClick={() => navigate('/generate')}
              className="flex items-center text-blue-600 hover:text-blue-700 mb-2"
            >
              <ArrowLeft className="h-4 w-4 mr-1" />
              Back to Generator
            </button>
            <h1 className="text-3xl font-bold text-gray-900">
              Generated Questions
            </h1>
            <p className="text-gray-600 mt-1">
              Your AI-generated exam paper is ready
            </p>
          </div>
          
          <div className="flex gap-3">
            <button
              onClick={() => setShowAnswers(!showAnswers)}
              className={`btn-md flex items-center ${
                showAnswers ? 'btn-secondary' : 'btn-primary'
              }`}
            >
              {showAnswers ? (
                <>
                  <EyeOff className="h-4 w-4 mr-2" />
                  Hide Answers
                </>
              ) : (
                <>
                  <Eye className="h-4 w-4 mr-2" />
                  Show Answers
                </>
              )}
            </button>
            
            <button
              onClick={handleDownload}
              disabled={downloading}
              className="btn-success btn-md"
            >
              {downloading ? (
                <>
                  <div className="spinner w-4 h-4 mr-2"></div>
                  Downloading...
                </>
              ) : (
                <>
                  <Download className="h-4 w-4 mr-2" />
                  Download Paper
                </>
              )}
            </button>
          </div>
        </div>

        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="card">
            <div className="card-body text-center">
              <Target className="h-8 w-8 text-blue-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-gray-900">
                {marks_distribution.total}
              </div>
              <div className="text-sm text-gray-600">Total Marks</div>
            </div>
          </div>
          
          <div className="card">
            <div className="card-body text-center">
              <CheckCircle className="h-8 w-8 text-green-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-gray-900">
                {questions.mcq.length + questions.short.length + questions.long.length}
              </div>
              <div className="text-sm text-gray-600">Total Questions</div>
            </div>
          </div>
          
          <div className="card">
            <div className="card-body text-center">
              <Clock className="h-8 w-8 text-orange-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-gray-900">3</div>
              <div className="text-sm text-gray-600">Hours (Suggested)</div>
            </div>
          </div>
          
          <div className="card">
            <div className="card-body text-center">
              <FileText className="h-8 w-8 text-purple-600 mx-auto mb-2" />
              <div className="text-2xl font-bold text-gray-900">3</div>
              <div className="text-sm text-gray-600">Sections</div>
            </div>
          </div>
        </div>

        {/* Marks Distribution */}
        <div className="card mb-8">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900">
              Marks Distribution
            </h2>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center">
                <div className="bg-blue-100 p-4 rounded-lg">
                  <div className="text-xl font-bold text-blue-600">
                    {marks_distribution.mcq} marks
                  </div>
                  <div className="text-sm text-gray-600">
                    Section A: MCQ ({questions.mcq.length} × 2)
                  </div>
                </div>
              </div>
              
              <div className="text-center">
                <div className="bg-green-100 p-4 rounded-lg">
                  <div className="text-xl font-bold text-green-600">
                    {marks_distribution.short} marks
                  </div>
                  <div className="text-sm text-gray-600">
                    Section B: Short ({questions.short.length} × 4)
                  </div>
                </div>
              </div>
              
              <div className="text-center">
                <div className="bg-purple-100 p-4 rounded-lg">
                  <div className="text-xl font-bold text-purple-600">
                    {marks_distribution.long} marks
                  </div>
                  <div className="text-sm text-gray-600">
                    Section C: Long ({questions.long.length} × 12)
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Questions Display */}
        <div className="space-y-8">
          {/* Section A: MCQ */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-xl font-semibold text-gray-900">
                Section A: Multiple Choice Questions ({marks_distribution.mcq} marks)
              </h2>
              <p className="text-sm text-gray-600 mt-1">
                Choose the correct answer for each question
              </p>
            </div>
            <div className="card-body space-y-6">
              {questions.mcq.map((q, index) => (
                <div key={index} className="border-b border-gray-200 pb-4 last:border-b-0">
                  <h3 className="font-medium text-gray-900 mb-3">
                    Q{index + 1}. {q.question} ({q.marks} marks)
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                    {Object.entries(q.options).map(([key, value]) => (
                      <div
                        key={key}
                        className={`p-3 rounded-lg border ${
                          showAnswers && key === q.correct_answer
                            ? 'bg-green-50 border-green-200'
                            : 'bg-gray-50 border-gray-200'
                        }`}
                      >
                        <span className="font-medium">{key})</span> {value}
                        {showAnswers && key === q.correct_answer && (
                          <span className="ml-2 text-green-600 text-sm">✓ Correct</span>
                        )}
                      </div>
                    ))}
                  </div>
                  {showAnswers && q.explanation && (
                    <div className="mt-3 p-3 bg-blue-50 rounded-lg">
                      <p className="text-sm text-blue-800">
                        <strong>Explanation:</strong> {q.explanation}
                      </p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Section B: Short Answer */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-xl font-semibold text-gray-900">
                Section B: Short Answer Questions ({marks_distribution.short} marks)
              </h2>
              <p className="text-sm text-gray-600 mt-1">
                Answer in 2-4 sentences
              </p>
            </div>
            <div className="card-body space-y-6">
              {questions.short.map((q, index) => (
                <div key={index} className="border-b border-gray-200 pb-4 last:border-b-0">
                  <h3 className="font-medium text-gray-900 mb-3">
                    Q{index + 11}. {q.question} ({q.marks} marks)
                  </h3>
                  {showAnswers && (
                    <div className="space-y-3">
                      {q.sample_answer && (
                        <div className="p-3 bg-green-50 rounded-lg">
                          <p className="text-sm text-green-800">
                            <strong>Sample Answer:</strong> {q.sample_answer}
                          </p>
                        </div>
                      )}
                      {q.key_points && (
                        <div className="p-3 bg-blue-50 rounded-lg">
                          <p className="text-sm text-blue-800">
                            <strong>Key Points:</strong> {q.key_points}
                          </p>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Section C: Long Answer */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-xl font-semibold text-gray-900">
                Section C: Long Answer Questions ({marks_distribution.long} marks)
              </h2>
              <p className="text-sm text-gray-600 mt-1">
                Answer in detail with examples
              </p>
            </div>
            <div className="card-body space-y-6">
              {questions.long.map((q, index) => (
                <div key={index} className="border-b border-gray-200 pb-4 last:border-b-0">
                  <h3 className="font-medium text-gray-900 mb-3">
                    Q{index + 16}. {q.question} ({q.marks} marks)
                  </h3>
                  {showAnswers && (
                    <div className="space-y-3">
                      {q.sample_answer && (
                        <div className="p-3 bg-green-50 rounded-lg">
                          <p className="text-sm text-green-800">
                            <strong>Sample Answer:</strong> {q.sample_answer}
                          </p>
                        </div>
                      )}
                      {q.key_points && (
                        <div className="p-3 bg-blue-50 rounded-lg">
                          <p className="text-sm text-blue-800">
                            <strong>Key Points to Cover:</strong> {q.key_points}
                          </p>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center mt-12">
          <button
            onClick={handleDownload}
            disabled={downloading}
            className="btn-primary btn-lg"
          >
            {downloading ? (
              <>
                <div className="spinner w-5 h-5 mr-2"></div>
                Downloading...
              </>
            ) : (
              <>
                <Download className="h-5 w-5 mr-2" />
                Download Complete Paper
              </>
            )}
          </button>
          
          <button
            onClick={handleGenerateNew}
            className="btn-secondary btn-lg"
          >
            <RotateCcw className="h-5 w-5 mr-2" />
            Generate New Questions
          </button>
        </div>
      </div>
    </div>
  );
};

export default ResultsPage;
