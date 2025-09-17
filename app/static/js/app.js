const { createApp } = Vue;

createApp({
  data() {
    return {
      messages: [],
      newMessage: '',
      sessionId: null,
    };
  },
  mounted() {
    this.sessionId = localStorage.getItem('sessionId') || this.generateSessionId();
    localStorage.setItem('sessionId', this.sessionId);
    this.startChat();
  },
  methods: {
    generateSessionId() {
      return 'session_' + Date.now() + Math.random().toString(36).substr(2, 9);
    },
    async startChat() {
      // Send an empty message to get the initial greeting
      const response = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: this.sessionId, message: '' }),
      });
      const data = await response.json();
      this.messages.push({ text: data.response, sender: 'bot' });
    },
    async sendMessage() {
      if (!this.newMessage.trim()) return;

      const userMessage = this.newMessage;
      this.messages.push({ text: userMessage, sender: 'user' });
      this.newMessage = '';

      // Scroll to the bottom
      this.$nextTick(() => {
        const chatWindow = this.$el.querySelector('.chat-window');
        chatWindow.scrollTop = chatWindow.scrollHeight;
      });
      
      const response = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: this.sessionId,
          message: userMessage,
        }),
      });

      const data = await response.json();
      this.messages.push({ text: data.response, sender: 'bot' });
      
      // Scroll to the bottom again
       this.$nextTick(() => {
        const chatWindow = this.$el.querySelector('.chat-window');
        chatWindow.scrollTop = chatWindow.scrollHeight;
      });
    },
  },
}).mount('#app');