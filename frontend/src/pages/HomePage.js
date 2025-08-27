import React from 'react';
import { Link } from 'react-router-dom';
import { 
  Brain, 
  FileText, 
  Image, 
  Upload, 
  Zap, 
  Target, 
  Clock, 
  CheckCircle,
  ArrowRight,
  Sparkles
} from 'lucide-react';

const HomePage = () => {
  const features = [
    {
      icon: Brain,
      title: 'AI-Powered Generation',
      description: 'Uses Google Gemini API and NER to create intelligent questions from your content'
    },
    {
      icon: FileText,
      title: 'Multiple Input Formats',
      description: 'Support for text, PDF, Word documents, PowerPoint, and images'
    },
    {
      icon: Target,
      title: 'Structured Format',
      description: 'Generates MCQ (20 marks), Short (20 marks), and Long (60 marks) questions'
    },
    {
      icon: Clock,
      title: 'Fast Processing',
      description: 'Quick turnaround time with advanced text processing and AI enhancement'
    }
  ];

  const workflow = [
    {
      step: 1,
      title: 'Upload Content',
      description: 'Upload your study material in any supported format',
      icon: Upload
    },
    {
      step: 2,
      title: 'AI Processing',
      description: 'Our AI extracts, expands, and analyzes your content',
      icon: Brain
    },
    {
      step: 3,
      title: 'Generate Questions',
      description: 'Automatically creates comprehensive exam questions',
      icon: Zap
    },
    {
      step: 4,
      title: 'Download Paper',
      description: 'Get your formatted exam paper with answer key',
      icon: CheckCircle
    }
  ];

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="pt-16 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center">
            {/* Hero Badge */}
            <div className="inline-flex items-center px-4 py-2 bg-blue-100 text-blue-800 rounded-full text-sm font-medium mb-6">
              <Sparkles className="h-4 w-4 mr-2" />
              AI-Powered Question Generation
            </div>

            {/* Hero Title */}
            <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6">
              Generate{' '}
              <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                Intelligent Exams
              </span>
              <br />
              in Minutes
            </h1>

            {/* Hero Description */}
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto leading-relaxed">
              Transform your study materials into comprehensive exam papers using advanced AI. 
              Upload text, documents, or images and get professionally formatted questions 
              with answer keys instantly.
            </p>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <Link
                to="/generate"
                className="btn-primary btn-lg group min-w-[200px]"
              >
                Upload Content
                <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
              </Link>
              <Link
                to="/topic-quiz"
                className="btn-success btn-lg group min-w-[200px]"
              >
                Topic-Based Quiz
                <Target className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
              </Link>
              <Link
                to="/about"
                className="btn-secondary btn-lg min-w-[200px]"
              >
                Learn More
              </Link>
            </div>

            {/* Stats */}
            <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8 max-w-3xl mx-auto">
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">100%</div>
                <div className="text-gray-600">Automated</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">5+</div>
                <div className="text-gray-600">File Formats</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">&lt; 2min</div>
                <div className="text-gray-600">Processing Time</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Powerful Features
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Everything you need to create professional exam papers from any source material
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <div
                key={index}
                className="card hover:shadow-lg transition-shadow duration-300"
              >
                <div className="card-body text-center">
                  <div className="bg-blue-100 w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-4">
                    <feature.icon className="h-6 w-6 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600">
                    {feature.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              How It Works
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Simple 4-step process to generate your exam papers
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {workflow.map((item, index) => (
              <div key={index} className="text-center">
                <div className="relative">
                  <div className="bg-blue-600 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                    <item.icon className="h-8 w-8 text-white" />
                  </div>
                  <div className="absolute -top-2 -right-2 bg-blue-100 text-blue-600 w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold">
                    {item.step}
                  </div>
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {item.title}
                </h3>
                <p className="text-gray-600">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Supported Formats Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Supported Input Formats
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Upload content in any format and let AI do the rest
            </p>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-5 gap-6 max-w-4xl mx-auto">
            {[
              { name: 'Text', ext: '.txt', icon: FileText },
              { name: 'PDF', ext: '.pdf', icon: FileText },
              { name: 'Word', ext: '.docx', icon: FileText },
              { name: 'PowerPoint', ext: '.pptx', icon: FileText },
              { name: 'Images', ext: '.jpg/.png', icon: Image },
            ].map((format, index) => (
              <div
                key={index}
                className="bg-gray-50 rounded-lg p-6 text-center hover:bg-gray-100 transition-colors"
              >
                <format.icon className="h-8 w-8 text-gray-600 mx-auto mb-2" />
                <div className="font-medium text-gray-900">{format.name}</div>
                <div className="text-sm text-gray-500">{format.ext}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-blue-600 to-indigo-600">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">
            Ready to Create Your First Exam?
          </h2>
          <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
            Join educators using AI to streamline their exam creation process
          </p>
          <Link
            to="/generate"
            className="inline-flex items-center px-8 py-3 bg-white text-blue-600 font-semibold rounded-lg hover:bg-gray-50 transition-colors group"
          >
            Get Started Now
            <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
          </Link>
        </div>
      </section>
    </div>
  );
};

export default HomePage;
