import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import '../App.css';
import { Mic, Image, Send, ThumbsUp, ThumbsDown, AlertCircle, History, Upload, MessageSquarePlus, BarChart3 } from 'lucide-react';

const API_URL = process.env.REACT_APP_BACKEND_URL || '';

function MainApp() {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('text');
  const [query, setQuery] = useState('');
  const [language, setLanguage] = useState('english'); // Default to English
  const [location, setLocation] = useState('');
  const [crop, setCrop] = useState('');
  const [season, setSeason] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [mediaRecorder, setMediaRecorder] = useState(null);
  const [showHistory, setShowHistory] = useState(false);
  
  // Multi-turn conversation state
  const [sessionId, setSessionId] = useState(null);
  const [conversationMessages, setConversationMessages] = useState([]);

  const districts = ['Thiruvananthapuram', 'Kollam', 'Pathanamthitta', 'Alappuzha', 'Kottayam', 'Idukki', 'Ernakulam', 'Thrissur', 'Palakkad', 'Malappuram', 'Kozhikode', 'Wayanad', 'Kannur', 'Kasaragod'];
  const crops = ['Coconut', 'Rubber', 'Pepper', 'Banana', 'Rice', 'Vegetables', 'Cardamom', 'Coffee', 'Tea', 'Cashew'];
  const seasons = ['Summer', 'Monsoon', 'Winter'];

  useEffect(() => {
    fetchHistory();
    initializeSession();
  }, []);
  
  // Initialize or restore conversation session
  const initializeSession = async () => {
    // Check for existing session in localStorage
    const storedSessionId = localStorage.getItem('krishi_session_id');
    
    if (storedSessionId) {
      // Restore existing session
      try {
        const res = await axios.get(`${API_URL}/api/conversation/session/${storedSessionId}`);
        setSessionId(storedSessionId);
        setConversationMessages(res.data.messages || []);
      } catch (error) {
        // Session not found or expired, create new one
        createNewSession();
      }
    } else {
      // Create new session
      createNewSession();
    }
  };
  
  const createNewSession = async () => {
    try {
      const res = await axios.post(`${API_URL}/api/conversation/session`, {
        language,
        context: {
          location: location || null,
          crop: crop || null,
          season: season || null
        }
      });
      
      const newSessionId = res.data.session_id;
      setSessionId(newSessionId);
      localStorage.setItem('krishi_session_id', newSessionId);
      setConversationMessages([]);
    } catch (error) {
      console.error('Error creating session:', error);
    }
  };
  
  const handleNewChat = async () => {
    if (sessionId) {
      try {
        await axios.delete(`${API_URL}/api/conversation/session/${sessionId}`);
      } catch (error) {
        console.error('Error clearing session:', error);
      }
    }
    
    localStorage.removeItem('krishi_session_id');
    setConversationMessages([]);
    setResponse(null);
    setQuery('');
    createNewSession();
  };

  const fetchHistory = async () => {
    try {
      const res = await axios.get(`${API_URL}/api/queries/history?limit=10`);
      setHistory(res.data.history || []);
    } catch (error) {
      console.error('Error fetching history:', error);
    }
  };

  const handleTextQuery = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    
    // Add user message to conversation immediately
    const userMessage = {
      role: 'user',
      content: query,
      timestamp: new Date().toISOString(),
      query_type: 'text'
    };
    setConversationMessages(prev => [...prev, userMessage]);
    const currentQuery = query;
    setQuery('');
    
    try {
      const res = await axios.post(`${API_URL}/api/conversation/ask?session_id=${sessionId}`, {
        query: currentQuery,
        language,
        context: {
          location: location || null,
          crop: crop || null,
          season: season || null
        }
      });
      
      // Add assistant response to conversation
      const assistantMessage = {
        role: 'assistant',
        content: res.data.response,
        timestamp: new Date().toISOString(),
        query_type: 'text',
        query_id: res.data.query_id
      };
      setConversationMessages(prev => [...prev, assistantMessage]);
      setResponse(res.data);
      fetchHistory();
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Failed to get response. Please try again.',
        timestamp: new Date().toISOString(),
        error: true
      };
      setConversationMessages(prev => [...prev, errorMessage]);
      setResponse({ error: 'Failed to get response. Please try again.' });
    } finally {
      setLoading(false);
    }
  };

  const handleImageUpload = async () => {
    if (!selectedImage) return;
    
    setLoading(true);
    setResponse(null);
    
    const formData = new FormData();
    formData.append('image', selectedImage);
    formData.append('query', query || 'ഈ ചെടി ചിത്രം വിശകലനം ചെയ്ത് എന്തെങ്കിലും രോഗങ്ങളോ പ്രശ്നങ്ങളോ കണ്ടെത്തുക. മലയാളത്തിൽ ശുപാർശകൾ നൽകുക.');
    formData.append('language', language);
    if (location) formData.append('location', location);
    if (crop) formData.append('crop', crop);
    if (season) formData.append('season', season);
    
    try {
      const res = await axios.post(`${API_URL}/api/query/upload-image`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setResponse(res.data);
      setSelectedImage(null);
      setImagePreview(null);
      setQuery('');
      fetchHistory();
    } catch (error) {
      console.error('Error:', error);
      setResponse({ error: 'Failed to analyze image. Please try again.' });
    } finally {
      setLoading(false);
    }
  };

  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      const chunks = [];
      
      recorder.ondataavailable = (e) => chunks.push(e.data);
      recorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'audio/webm' });
        setAudioBlob(blob);
      };
      
      recorder.start();
      setMediaRecorder(recorder);
      setIsRecording(true);
    } catch (error) {
      console.error('Error accessing microphone:', error);
      alert('Could not access microphone. Please check permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorder) {
      mediaRecorder.stop();
      mediaRecorder.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
    }
  };

  const handleAudioUpload = async () => {
    if (!audioBlob) return;
    
    setLoading(true);
    setResponse(null);
    
    const formData = new FormData();
    formData.append('audio', audioBlob, 'recording.webm');
    formData.append('language', language);
    if (location) formData.append('location', location);
    if (crop) formData.append('crop', crop);
    if (season) formData.append('season', season);
    
    try {
      const res = await axios.post(`${API_URL}/api/query/upload-audio`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setResponse(res.data);
      setAudioBlob(null);
      fetchHistory();
    } catch (error) {
      console.error('Error:', error);
      setResponse({ error: 'Failed to process audio. Please try again.' });
    } finally {
      setLoading(false);
    }
  };

  const handleFeedback = async (queryId, rating) => {
    try {
      await axios.post(`${API_URL}/api/query/feedback`, {
        query_id: queryId,
        rating
      });
      alert(language === 'malayalam' ? 'ഫീഡ്ബാക്ക് സമർപ്പിച്ചു. നന്ദി!' : 'Feedback submitted. Thank you!');
    } catch (error) {
      console.error('Error submitting feedback:', error);
    }
  };

  const handleEscalate = async (queryId) => {
    const reason = prompt(language === 'malayalam' ? 'എസ്കലേഷൻ കാരണം നൽകുക:' : 'Enter escalation reason:');
    if (!reason) return;
    
    try {
      await axios.post(`${API_URL}/api/query/escalate`, {
        query_id: queryId,
        reason
      });
      alert(language === 'malayalam' ? 'കൃഷി ഓഫീസർക്ക് അയച്ചു' : 'Escalated to officer');
    } catch (error) {
      console.error('Error escalating:', error);
    }
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo-section">
            <div className="logo-icon">🌾</div>
            <div>
              <h1 className="logo-title">Digital Krishi Officer</h1>
              <p className="logo-subtitle">
                {language === 'malayalam' ? 'നിങ്ങളുടെ ഡിജിറ്റൽ കൃഷി ഉപദേഷ്ടാവ്' : 'Your Digital Agriculture Advisor'}
              </p>
            </div>
          </div>
          <div className="header-actions">
            <div className="language-switcher">
              <button
                className={`lang-btn ${language === 'english' ? 'active' : ''}`}
                onClick={() => setLanguage('english')}
                data-testid="lang-english-btn"
              >
                English
              </button>
              <button
                className={`lang-btn ${language === 'malayalam' ? 'active' : ''}`}
                onClick={() => setLanguage('malayalam')}
                data-testid="lang-malayalam-btn"
              >
                മലയാളം
              </button>
            </div>
            <button 
              className="history-btn"
              onClick={() => navigate('/admin')}
              data-testid="admin-btn"
            >
              <BarChart3 size={20} />
              <span>{language === 'malayalam' ? 'അഡ്മിൻ' : 'Admin'}</span>
            </button>
            <button 
              className="history-btn"
              onClick={() => setShowHistory(!showHistory)}
              data-testid="history-toggle-btn"
            >
              <History size={20} />
              <span>{language === 'malayalam' ? 'ചരിത്രം' : 'History'}</span>
            </button>
          </div>
        </div>
      </header>

      <div className="main-container">
        {/* Sidebar */}
        <aside className={`sidebar ${showHistory ? 'show' : ''}`}>
          <h3 className="sidebar-title">
            {language === 'malayalam' ? 'അടുത്തിടെയുള്ള ചോദ്യങ്ങൾ' : 'Recent Queries'}
          </h3>
          <div className="history-list">
            {history.map((item, index) => (
              <div key={index} className="history-item" data-testid={`history-item-${index}`}>
                <div className="history-type">
                  {item.query_type === 'text' && '📝'}
                  {item.query_type === 'image' && '🖼️'}
                  {item.query_type === 'audio' && '🎤'}
                </div>
                <div className="history-content">
                  <p className="history-query">{item.query_text}</p>
                  <span className="history-time">
                    {new Date(item.timestamp).toLocaleDateString('en-IN', { 
                      month: 'short', 
                      day: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </aside>

        {/* Main Content */}
        <main className="content">
          {/* New Chat Button */}
          {conversationMessages.length > 0 && (
            <div className="new-chat-container">
              <button 
                onClick={handleNewChat}
                className="new-chat-btn"
                data-testid="new-chat-btn"
              >
                <MessageSquarePlus size={18} />
                {language === 'malayalam' ? 'പുതിയ സംഭാഷണം' : 'New Chat'}
              </button>
            </div>
          )}
          
          {/* Conversation Messages */}
          {conversationMessages.length > 0 && (
            <div className="conversation-container" data-testid="conversation-container">
              {conversationMessages.map((msg, index) => (
                <div 
                  key={index} 
                  className={`message ${msg.role}`}
                  data-testid={`message-${msg.role}-${index}`}
                >
                  <div className="message-avatar">
                    {msg.role === 'user' ? '👨‍🌾' : '🌾'}
                  </div>
                  <div className="message-content">
                    <div className="message-text">{msg.content}</div>
                    <div className="message-time">
                      {new Date(msg.timestamp).toLocaleTimeString('en-IN', {
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </div>
                    {msg.role === 'assistant' && msg.query_id && !msg.error && (
                      <div className="message-actions">
                        <button 
                          onClick={() => handleFeedback(msg.query_id, 5)}
                          className="feedback-btn"
                          title={language === 'malayalam' ? 'സഹായകരമായി' : 'Helpful'}
                        >
                          <ThumbsUp size={16} />
                        </button>
                        <button 
                          onClick={() => handleFeedback(msg.query_id, 1)}
                          className="feedback-btn"
                          title={language === 'malayalam' ? 'സഹായകരമല്ല' : 'Not Helpful'}
                        >
                          <ThumbsDown size={16} />
                        </button>
                        <button 
                          onClick={() => handleEscalate(msg.query_id)}
                          className="escalate-btn"
                          title={language === 'malayalam' ? 'ഓഫീസറെ ബന്ധപ്പെടുക' : 'Contact Officer'}
                        >
                          <AlertCircle size={16} />
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="message assistant">
                  <div className="message-avatar">🌾</div>
                  <div className="message-content">
                    <div className="typing-indicator">
                      <span></span><span></span><span></span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
          
          {/* Welcome Section - Show only if no conversation */}
          {conversationMessages.length === 0 && (
            <div className="welcome-section">
              <h2 className="welcome-title">
                {language === 'malayalam' ? 'നമസ്കാരം കൃഷിക്കാരേ!' : 'Welcome Farmer!'}
              </h2>
              <p className="welcome-text">
                {language === 'malayalam' 
                  ? 'നിങ്ങളുടെ കൃഷിയുമായി ബന്ധപ്പെട്ട ചോദ്യങ്ങൾ ചോദിക്കൂ. ടെക്സ്റ്റ്, ശബ്ദം, അല്ലെങ്കിൽ ചിത്രം വഴി സഹായം നേടൂ.'
                  : 'Ask your farming questions via text, voice, or image. Get instant expert advice.'}
              </p>
            </div>
          )}

          {/* Context Inputs */}
          <div className="context-section">
            <div className="context-grid">
              <select 
                value={location} 
                onChange={(e) => setLocation(e.target.value)}
                className="context-input"
                data-testid="location-select"
              >
                <option value="">{language === 'malayalam' ? 'സ്ഥലം തിരഞ്ഞെടുക്കുക' : 'Select Location'}</option>
                {districts.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
              
              <select 
                value={crop} 
                onChange={(e) => setCrop(e.target.value)}
                className="context-input"
                data-testid="crop-select"
              >
                <option value="">{language === 'malayalam' ? 'വിള തിരഞ്ഞെടുക്കുക' : 'Select Crop'}</option>
                {crops.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
              
              <select 
                value={season} 
                onChange={(e) => setSeason(e.target.value)}
                className="context-input"
                data-testid="season-select"
              >
                <option value="">{language === 'malayalam' ? 'സീസൺ' : 'Season'}</option>
                {seasons.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
          </div>

          {/* Tab Navigation */}
          <div className="tabs">
            <button 
              className={`tab ${activeTab === 'text' ? 'active' : ''}`}
              onClick={() => setActiveTab('text')}
              data-testid="text-tab-btn"
            >
              <Send size={18} />
              {language === 'malayalam' ? 'ടെക്സ്റ്റ്' : 'Text'}
            </button>
            <button 
              className={`tab ${activeTab === 'voice' ? 'active' : ''}`}
              onClick={() => setActiveTab('voice')}
              data-testid="voice-tab-btn"
            >
              <Mic size={18} />
              {language === 'malayalam' ? 'ശബ്ദം' : 'Voice'}
            </button>
            <button 
              className={`tab ${activeTab === 'image' ? 'active' : ''}`}
              onClick={() => setActiveTab('image')}
              data-testid="image-tab-btn"
            >
              <Image size={18} />
              {language === 'malayalam' ? 'ചിത്രം' : 'Image'}
            </button>
          </div>

          {/* Tab Content */}
          <div className="tab-content">
            {/* Text Tab */}
            {activeTab === 'text' && (
              <div className="input-section">
                <textarea
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={language === 'malayalam' ? 'നിങ്ങളുടെ ചോദ്യം ഇവിടെ ടൈപ്പ് ചെയ്യുക...' : 'Type your question here...'}
                  className="query-textarea"
                  rows="4"
                  data-testid="text-query-input"
                />
                <button 
                  onClick={handleTextQuery} 
                  disabled={loading || !query.trim()}
                  className="submit-btn"
                  data-testid="text-submit-btn"
                >
                  {loading ? (
                    <span className="loading-spinner">⏳</span>
                  ) : (
                    <>
                      <Send size={20} />
                      {language === 'malayalam' ? 'അയയ്ക്കുക' : 'Submit'}
                    </>
                  )}
                </button>
              </div>
            )}

            {/* Voice Tab */}
            {activeTab === 'voice' && (
              <div className="voice-section">
                <div className="voice-recorder">
                  {!audioBlob ? (
                    <>
                      <button
                        onClick={isRecording ? stopRecording : startRecording}
                        className={`record-btn ${isRecording ? 'recording' : ''}`}
                        data-testid="record-btn"
                      >
                        <Mic size={32} />
                      </button>
                      <p className="voice-instruction">
                        {isRecording 
                          ? (language === 'malayalam' ? 'റെക്കോർഡിംഗ്... നിർത്താൻ ക്ലിക്ക് ചെയ്യുക' : 'Recording... Click to stop')
                          : (language === 'malayalam' ? 'റെക്കോർഡ് ചെയ്യാൻ ക്ലിക്ക് ചെയ്യുക' : 'Click to record')}
                      </p>
                    </>
                  ) : (
                    <>
                      <div className="audio-ready">
                        <p>{language === 'malayalam' ? '🎤 ഓഡിയോ റെക്കോർഡ് ചെയ്തു' : '🎤 Audio recorded'}</p>
                        <button onClick={() => setAudioBlob(null)} className="cancel-btn">
                          {language === 'malayalam' ? 'മാറ്റുക' : 'Change'}
                        </button>
                      </div>
                      <button 
                        onClick={handleAudioUpload} 
                        disabled={loading}
                        className="submit-btn"
                        data-testid="audio-submit-btn"
                      >
                        {loading ? '⏳' : (language === 'malayalam' ? 'വിശകലനം ചെയ്യുക' : 'Analyze')}
                      </button>
                    </>
                  )}
                </div>
              </div>
            )}

            {/* Image Tab */}
            {activeTab === 'image' && (
              <div className="image-section">
                <div className="image-upload-area">
                  {!imagePreview ? (
                    <label className="upload-label" data-testid="image-upload-label">
                      <Upload size={48} />
                      <p>{language === 'malayalam' ? 'വിള ചിത്രം അപ്ലോഡ് ചെയ്യുക' : 'Upload crop image'}</p>
                      <input 
                        type="file" 
                        accept="image/*" 
                        onChange={handleImageSelect}
                        style={{ display: 'none' }}
                      />
                    </label>
                  ) : (
                    <div className="image-preview">
                      <img src={imagePreview} alt="Preview" />
                      <button onClick={() => { setImagePreview(null); setSelectedImage(null); }} className="remove-btn">
                        ✕
                      </button>
                    </div>
                  )}
                </div>
                {imagePreview && (
                  <>
                    <textarea
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      placeholder={language === 'malayalam' ? 'അധിക വിശദാംശങ്ങൾ (ഓപ്ഷണൽ)' : 'Additional details (optional)'}
                      className="query-textarea"
                      rows="2"
                      data-testid="image-query-input"
                    />
                    <button 
                      onClick={handleImageUpload} 
                      disabled={loading}
                      className="submit-btn"
                      data-testid="image-submit-btn"
                    >
                      {loading ? '⏳' : (language === 'malayalam' ? 'വിശകലനം ചെയ്യുക' : 'Analyze')}
                    </button>
                  </>
                )}
              </div>
            )}
          </div>

          {/* Response Section */}
          {response && (
            <div className="response-section" data-testid="response-section">
              <div className="response-header">
                <h3>{language === 'malayalam' ? '💡 ഉപദേശം' : '💡 Advice'}</h3>
              </div>
              <div className="response-content">
                {response.error ? (
                  <div className="error-message">
                    <AlertCircle size={20} />
                    <span>{response.error}</span>
                  </div>
                ) : (
                  <>
                    <div className="response-text" data-testid="response-text">
                      {response.response}
                    </div>
                    {response.query_id && (
                      <div className="response-actions">
                        <div className="feedback-buttons">
                          <button 
                            onClick={() => handleFeedback(response.query_id, 5)}
                            className="feedback-btn"
                            data-testid="feedback-thumbs-up"
                          >
                            <ThumbsUp size={18} />
                          </button>
                          <button 
                            onClick={() => handleFeedback(response.query_id, 1)}
                            className="feedback-btn"
                            data-testid="feedback-thumbs-down"
                          >
                            <ThumbsDown size={18} />
                          </button>
                        </div>
                        <button 
                          onClick={() => handleEscalate(response.query_id)}
                          className="escalate-btn"
                          data-testid="escalate-btn"
                        >
                          <AlertCircle size={18} />
                          {language === 'malayalam' ? 'ഓഫീസറുമായി ബന്ധപ്പെടുക' : 'Contact Officer'}
                        </button>
                      </div>
                    )}
                  </>
                )}
              </div>
            </div>
          )}
        </main>
      </div>

      {/* Footer */}
      <footer className="footer">
        <p>{language === 'malayalam' ? 'കൃഷിഭവനുകളുമായി ചേർന്ന് പ്രവർത്തിക്കുന്നു' : 'Powered by Krishibhavans'}</p>
      </footer>
    </div>
  );
}

export default MainApp;
