import React from 'react';
import { 
  Brain, 
  Zap, 
  Shield, 
  Users, 
  Target, 
  Lightbulb,
  CheckCircle,
  ArrowRight
} from 'lucide-react';

const AboutPage = () => {
  const features = [
    {
      icon: Brain,
      title: 'Advanced AI Processing',
      description: 'Powered by Google Gemini API for intelligent content understanding and question generation'
    },
    {
      icon: Zap,
      title: 'Lightning Fast',
      description: 'Generate comprehensive exam papers in under 2 minutes with optimized processing pipeline'
    },
    {
      icon: Shield,
      title: 'Reliable & Accurate',
      description: 'Named Entity Recognition ensures relevant and accurate question generation from your content'
    },
    {
      icon: Users,
      title: 'Multi-Format Support',
      description: 'Accepts text, PDF, Word documents, PowerPoint presentations, and images with OCR capability'
    }
  ];

  const techStack = [
    {
      category: 'Frontend',
      technologies: ['React', 'Tailwind CSS', 'React Router', 'Axios'],
      description: 'Modern, responsive user interface built with React and styled with Tailwind CSS'
    },
    {
      category: 'Backend',
      technologies: ['Python', 'Flask', 'Flask-CORS'],
      description: 'Robust API server handling file processing and AI integration'
    },
    {
      category: 'AI & ML',
      technologies: ['Google Gemini API', 'spaCy NER', 'Tesseract OCR'],
      description: 'Advanced AI models for content understanding and question generation'
    },
    {
      category: 'Processing',
      technologies: ['PyPDF2', 'python-docx', 'python-pptx', 'Pillow'],
      description: 'Comprehensive file processing for multiple document formats'
    }
  ];

  const workflow = [
    {
      step: 1,
      title: 'Content Ingestion',
      description: 'Upload files or paste text. Our system supports PDF, DOCX, PPTX, images, and plain text.',
      details: ['File validation and size checking', 'OCR processing for images', 'Text extraction from documents']
    },
    {
      step: 2,
      title: 'AI Enhancement',
      description: 'Google Gemini API expands and normalizes your content for comprehensive coverage.',
      details: ['Content expansion and enrichment', 'Context enhancement', 'Technical term identification']
    },
    {
      step: 3,
      title: 'Entity Recognition',
      description: 'spaCy NER identifies key topics, concepts, and entities for targeted question generation.',
      details: ['Named entity extraction', 'Topic identification', 'Concept mapping']
    },
    {
      step: 4,
      title: 'Question Generation',
      description: 'AI generates structured questions following standard exam formats.',
      details: ['MCQ with distractors', 'Short answer questions', 'Long answer questions', 'Answer key generation']
    }
  ];

  return (
    <div className="min-h-screen py-12">
      {/* Hero Section */}
      <section className="px-4 sm:px-6 lg:px-8 mb-20">
        <div className="max-w-4xl mx-auto text-center">
          <div className="bg-gradient-to-r from-blue-600 to-indigo-600 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
            <Brain className="h-10 w-10 text-white" />
          </div>
          
          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
            About AI Quiz Generator
          </h1>
          
          <p className="text-xl text-gray-600 leading-relaxed">
            An intelligent examination paper generation system that transforms your study materials 
            into comprehensive, professionally formatted exam questions using advanced AI and 
            machine learning technologies.
          </p>
        </div>
      </section>

      {/* Features Section */}
      <section className="px-4 sm:px-6 lg:px-8 mb-20">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
            Key Features
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="card hover:shadow-lg transition-shadow">
                <div className="card-body text-center">
                  <div className="bg-blue-100 w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-4">
                    <feature.icon className="h-6 w-6 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600 text-sm">
                    {feature.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="bg-gray-50 py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
            How It Works
          </h2>
          
          <div className="space-y-12">
            {workflow.map((item, index) => (
              <div key={index} className="flex flex-col lg:flex-row items-center gap-8">
                <div className={`lg:w-1/2 ${index % 2 === 1 ? 'lg:order-2' : ''}`}>
                  <div className="card">
                    <div className="card-body">
                      <div className="flex items-center mb-4">
                        <div className="bg-blue-600 text-white w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold mr-3">
                          {item.step}
                        </div>
                        <h3 className="text-xl font-semibold text-gray-900">
                          {item.title}
                        </h3>
                      </div>
                      
                      <p className="text-gray-600 mb-4">
                        {item.description}
                      </p>
                      
                      <ul className="space-y-2">
                        {item.details.map((detail, detailIndex) => (
                          <li key={detailIndex} className="flex items-center text-sm text-gray-600">
                            <CheckCircle className="h-4 w-4 text-green-600 mr-2 flex-shrink-0" />
                            {detail}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
                
                <div className={`lg:w-1/2 ${index % 2 === 1 ? 'lg:order-1' : ''}`}>
                  <div className="bg-gradient-to-br from-blue-100 to-indigo-100 rounded-lg p-8 text-center">
                    <div className="bg-white w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                      <Target className="h-8 w-8 text-blue-600" />
                    </div>
                    <h4 className="text-lg font-semibold text-gray-900 mb-2">
                      Step {item.step}
                    </h4>
                    <p className="text-gray-600">
                      Automated processing ensures accuracy and efficiency
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Technology Stack Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
            Technology Stack
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {techStack.map((tech, index) => (
              <div key={index} className="card">
                <div className="card-body">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">
                    {tech.category}
                  </h3>
                  
                  <div className="flex flex-wrap gap-2 mb-4">
                    {tech.technologies.map((technology, techIndex) => (
                      <span
                        key={techIndex}
                        className="badge-primary"
                      >
                        {technology}
                      </span>
                    ))}
                  </div>
                  
                  <p className="text-gray-600 text-sm">
                    {tech.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Question Format Section */}
      <section className="bg-gradient-to-r from-blue-600 to-indigo-600 py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl font-bold text-white mb-8">
            Standardized Question Format
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white rounded-lg p-6">
              <div className="text-3xl font-bold text-blue-600 mb-2">10</div>
              <div className="text-lg font-semibold text-gray-900 mb-2">MCQ Questions</div>
              <div className="text-sm text-gray-600 mb-3">2 marks each = 20 marks</div>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Multiple choice with 4 options</li>
                <li>• Plausible distractors</li>
                <li>• Clear explanations</li>
              </ul>
            </div>
            
            <div className="bg-white rounded-lg p-6">
              <div className="text-3xl font-bold text-green-600 mb-2">5</div>
              <div className="text-lg font-semibold text-gray-900 mb-2">Short Questions</div>
              <div className="text-sm text-gray-600 mb-3">4 marks each = 20 marks</div>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Concept-based questions</li>
                <li>• 2-4 sentence answers</li>
                <li>• Key point guidance</li>
              </ul>
            </div>
            
            <div className="bg-white rounded-lg p-6">
              <div className="text-3xl font-bold text-purple-600 mb-2">5</div>
              <div className="text-lg font-semibold text-gray-900 mb-2">Long Questions</div>
              <div className="text-sm text-gray-600 mb-3">12 marks each = 60 marks</div>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Analytical questions</li>
                <li>• Detailed explanations</li>
                <li>• Critical thinking focus</li>
              </ul>
            </div>
          </div>
          
          <div className="mt-8 text-white">
            <p className="text-lg font-semibold">Total: 100 marks | Suggested time: 3 hours</p>
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
            Why Choose Our Platform?
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="space-y-6">
              <div className="flex items-start">
                <Lightbulb className="h-6 w-6 text-yellow-600 mt-1 mr-3 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Intelligent Content Analysis</h3>
                  <p className="text-gray-600 text-sm">Advanced NLP techniques ensure relevant and accurate question generation</p>
                </div>
              </div>
              
              <div className="flex items-start">
                <Target className="h-6 w-6 text-blue-600 mt-1 mr-3 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Exam-Ready Format</h3>
                  <p className="text-gray-600 text-sm">Questions follow standard academic examination patterns and marking schemes</p>
                </div>
              </div>
              
              <div className="flex items-start">
                <Zap className="h-6 w-6 text-green-600 mt-1 mr-3 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Time Efficient</h3>
                  <p className="text-gray-600 text-sm">Reduce question preparation time from hours to minutes</p>
                </div>
              </div>
            </div>
            
            <div className="space-y-6">
              <div className="flex items-start">
                <Shield className="h-6 w-6 text-purple-600 mt-1 mr-3 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Quality Assurance</h3>
                  <p className="text-gray-600 text-sm">AI-powered validation ensures question quality and relevance</p>
                </div>
              </div>
              
              <div className="flex items-start">
                <Users className="h-6 w-6 text-indigo-600 mt-1 mr-3 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Educator Friendly</h3>
                  <p className="text-gray-600 text-sm">Designed for teachers, professors, and educational institutions</p>
                </div>
              </div>
              
              <div className="flex items-start">
                <CheckCircle className="h-6 w-6 text-green-600 mt-1 mr-3 flex-shrink-0" />
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Complete Solution</h3>
                  <p className="text-gray-600 text-sm">Includes questions, answer keys, and marking guidelines</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="bg-gray-50 py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Ready to Transform Your Question Creation Process?
          </h2>
          <p className="text-gray-600 mb-8">
            Start generating professional exam papers in minutes with our AI-powered platform
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <a
              href="/generate"
              className="btn-primary btn-lg group"
            >
              Start Generating Questions
              <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
            </a>
            <a
              href="/"
              className="btn-secondary btn-lg"
            >
              Learn More
            </a>
          </div>
        </div>
      </section>
    </div>
  );
};

export default AboutPage;
