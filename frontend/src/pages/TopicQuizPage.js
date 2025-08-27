import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { 
  BookOpen, 
  Check, 
  Search, 
  Loader2, 
  Brain,
  ChevronRight,
  Filter,
  Star,
  Target
} from 'lucide-react';
import { getTopics, searchTopics, generateTopicQuestions } from '../services/api';

const TopicQuizPage = () => {
  const navigate = useNavigate();
  const [topics, setTopics] = useState([]);
  const [selectedTopic, setSelectedTopic] = useState(null);
  const [selectedSubtopics, setSelectedSubtopics] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [step, setStep] = useState(1); // 1: Select Topic, 2: Select Subtopics, 3: Generate

  useEffect(() => {
    fetchTopics();
  }, []);

  const fetchTopics = async () => {
    try {
      setLoading(true);
      const response = await getTopics();
      setTopics(response.data.topics);
    } catch (error) {
      toast.error('Failed to load topics');
      console.error('Error fetching topics:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }

    try {
      const response = await searchTopics({ query: searchQuery });
      setSearchResults(response.data.results);
    } catch (error) {
      toast.error('Search failed');
      console.error('Error searching topics:', error);
    }
  };

  const handleTopicSelect = (topic) => {
    setSelectedTopic(topic);
    setSelectedSubtopics([]);
    setStep(2);
  };

  const handleSubtopicToggle = (subtopic) => {
    setSelectedSubtopics(prev => {
      if (prev.includes(subtopic)) {
        return prev.filter(item => item !== subtopic);
      } else {
        return [...prev, subtopic];
      }
    });
  };

  const handleGenerateQuestions = async () => {
    if (!selectedTopic) {
      toast.error('Please select a topic first');
      return;
    }

    setGenerating(true);
    setStep(3);

    try {
      const response = await generateTopicQuestions({
        topic_id: selectedTopic.id,
        subtopics: selectedSubtopics.length > 0 ? selectedSubtopics : undefined
      });

      // Store results in localStorage for the results page
      localStorage.setItem('quizResults', JSON.stringify(response.data));
      
      toast.success('Questions generated successfully!');
      
      // Navigate to results after a short delay
      setTimeout(() => {
        navigate('/results');
      }, 1500);

    } catch (error) {
      console.error('Error:', error);
      toast.error(error.response?.data?.error || 'Failed to generate questions');
      setStep(2);
    } finally {
      setGenerating(false);
    }
  };

  const resetSelection = () => {
    setSelectedTopic(null);
    setSelectedSubtopics([]);
    setSearchQuery('');
    setSearchResults([]);
    setStep(1);
  };

  if (generating) {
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
                  Generating Topic-Based Questions
                </h2>
                <p className="text-gray-600">
                  Creating questions for {selectedTopic?.name}
                  {selectedSubtopics.length > 0 && (
                    <span className="block text-sm mt-1">
                      Focus: {selectedSubtopics.slice(0, 3).join(', ')}
                      {selectedSubtopics.length > 3 && ` (+${selectedSubtopics.length - 3} more)`}
                    </span>
                  )}
                </p>
              </div>

              <div className="flex items-center justify-center">
                <Loader2 className="h-6 w-6 text-blue-600 animate-spin" />
              </div>

              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm text-gray-600">
                  AI is analyzing the topic content and generating comprehensive questions...
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            Topic-Based Quiz Generator
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Choose from predefined topics and subtopics to generate focused quiz questions
          </p>
        </div>

        {/* Step Indicator */}
        <div className="flex items-center justify-center mb-8">
          <div className="flex items-center space-x-4">
            <div className={`flex items-center space-x-2 ${step >= 1 ? 'text-blue-600' : 'text-gray-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 1 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
                1
              </div>
              <span className="font-medium">Select Topic</span>
            </div>
            <ChevronRight className="h-5 w-5 text-gray-400" />
            <div className={`flex items-center space-x-2 ${step >= 2 ? 'text-blue-600' : 'text-gray-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 2 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
                2
              </div>
              <span className="font-medium">Choose Subtopics</span>
            </div>
            <ChevronRight className="h-5 w-5 text-gray-400" />
            <div className={`flex items-center space-x-2 ${step >= 3 ? 'text-blue-600' : 'text-gray-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 3 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
                3
              </div>
              <span className="font-medium">Generate</span>
            </div>
          </div>
        </div>

        {step === 1 && (
          <div className="space-y-8">
            {/* Search */}
            <div className="card">
              <div className="card-body">
                <div className="flex items-center space-x-4">
                  <div className="flex-1">
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                      placeholder="Search topics or subtopics..."
                      className="input"
                    />
                  </div>
                  <button
                    onClick={handleSearch}
                    className="btn-primary btn-md"
                  >
                    <Search className="h-4 w-4 mr-2" />
                    Search
                  </button>
                </div>
              </div>
            </div>

            {/* Search Results */}
            {searchResults.length > 0 && (
              <div className="card">
                <div className="card-header">
                  <h3 className="text-lg font-semibold text-gray-900">
                    Search Results for "{searchQuery}"
                  </h3>
                </div>
                <div className="card-body">
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {searchResults.map((topic) => (
                      <div
                        key={topic.id}
                        onClick={() => handleTopicSelect(topic)}
                        className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 cursor-pointer transition-colors"
                      >
                        <div className="flex items-center justify-between mb-2">
                          <h4 className="font-medium text-gray-900">{topic.name}</h4>
                          <Target className="h-4 w-4 text-blue-600" />
                        </div>
                        <p className="text-sm text-gray-600 mb-2">
                          {topic.subtopics.length} subtopics available
                        </p>
                        {topic.matching_subtopics && (
                          <div className="flex flex-wrap gap-1">
                            {topic.matching_subtopics.slice(0, 3).map((subtopic, index) => (
                              <span key={index} className="badge-primary text-xs">
                                {subtopic}
                              </span>
                            ))}
                            {topic.matching_subtopics.length > 3 && (
                              <span className="text-xs text-gray-500">
                                +{topic.matching_subtopics.length - 3}
                              </span>
                            )}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* All Topics */}
            <div className="card">
              <div className="card-header">
                <h3 className="text-lg font-semibold text-gray-900 flex items-center">
                  <BookOpen className="h-5 w-5 mr-2 text-blue-600" />
                  Available Topics
                </h3>
              </div>
              <div className="card-body">
                {loading ? (
                  <div className="flex items-center justify-center py-8">
                    <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
                    <span className="ml-2 text-gray-600">Loading topics...</span>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {topics.map((topic) => (
                      <div
                        key={topic.id}
                        onClick={() => handleTopicSelect(topic)}
                        className="p-6 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 cursor-pointer transition-colors group"
                      >
                        <div className="flex items-center justify-between mb-3">
                          <h4 className="font-semibold text-gray-900 group-hover:text-blue-600">
                            {topic.name}
                          </h4>
                          <Star className="h-5 w-5 text-gray-400 group-hover:text-blue-600" />
                        </div>
                        <p className="text-sm text-gray-600 mb-3">
                          {topic.subtopics.length} subtopics available
                        </p>
                        <div className="flex flex-wrap gap-1">
                          {topic.subtopics.slice(0, 4).map((subtopic, index) => (
                            <span key={index} className="badge-secondary text-xs">
                              {subtopic}
                            </span>
                          ))}
                          {topic.subtopics.length > 4 && (
                            <span className="text-xs text-gray-500">
                              +{topic.subtopics.length - 4} more
                            </span>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {step === 2 && selectedTopic && (
          <div className="space-y-8">
            {/* Selected Topic Info */}
            <div className="card">
              <div className="card-body">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {selectedTopic.name}
                    </h3>
                    <p className="text-gray-600">
                      Select specific subtopics to focus on, or leave all unselected for general questions
                    </p>
                  </div>
                  <button
                    onClick={resetSelection}
                    className="btn-secondary btn-sm"
                  >
                    Change Topic
                  </button>
                </div>
              </div>
            </div>

            {/* Subtopics Selection */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold text-gray-900 flex items-center">
                    <Filter className="h-5 w-5 mr-2 text-blue-600" />
                    Choose Subtopics ({selectedSubtopics.length} selected)
                  </h3>
                  {selectedSubtopics.length > 0 && (
                    <button
                      onClick={() => setSelectedSubtopics([])}
                      className="text-sm text-blue-600 hover:text-blue-700"
                    >
                      Clear all
                    </button>
                  )}
                </div>
              </div>
              <div className="card-body">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {selectedTopic.subtopics.map((subtopic) => (
                    <div
                      key={subtopic}
                      onClick={() => handleSubtopicToggle(subtopic)}
                      className={`p-4 border rounded-lg cursor-pointer transition-all ${
                        selectedSubtopics.includes(subtopic)
                          ? 'border-blue-500 bg-blue-50 text-blue-900'
                          : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-medium">{subtopic}</span>
                        {selectedSubtopics.includes(subtopic) && (
                          <Check className="h-4 w-4 text-blue-600" />
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Generate Button */}
            <div className="flex justify-center">
              <button
                onClick={handleGenerateQuestions}
                disabled={generating}
                className="btn-primary btn-lg"
              >
                {generating ? (
                  <>
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    Generate Questions
                    <ChevronRight className="ml-2 h-5 w-5" />
                  </>
                )}
              </button>
            </div>

            {/* Selected Summary */}
            {selectedSubtopics.length > 0 && (
              <div className="bg-blue-50 rounded-lg p-4">
                <h4 className="font-medium text-blue-900 mb-2">
                  Questions will focus on:
                </h4>
                <div className="flex flex-wrap gap-2">
                  {selectedSubtopics.map((subtopic) => (
                    <span key={subtopic} className="badge-primary">
                      {subtopic}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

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

export default TopicQuizPage;
