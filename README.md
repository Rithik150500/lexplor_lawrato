# Legal Memo Generator

An AI-powered web application that generates comprehensive legal memorandums using OpenAI's GPT-5 with web search capabilities and high reasoning effort.

## Features

- **GPT-5 Integration**: Uses OpenAI's most advanced model with high reasoning effort for deep legal analysis
- **Web Search**: Automatically searches the web for current legal information, statutes, and case law
- **Structured Output**: Generates well-organized legal memos with:
  - Issues Presented
  - Detailed Analysis and Discussion
  - Legal Framework Application
  - Conclusions
  - Actionable Recommendations (prioritized)
  - Citations and Sources
- **Modern UI**: Clean, responsive web interface
- **Export Functionality**: Download memos as text files

## Architecture

### Backend (Python/Flask)
- Flask web server
- OpenAI Responses API integration
- Structured outputs using JSON Schema
- Web search tool integration

### Frontend
- Pure HTML/CSS/JavaScript
- Responsive design
- Real-time status updates
- Citation display with clickable links

## Prerequisites

- Python 3.8 or higher
- OpenAI API key with access to GPT-5
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lexplor_lawrato
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

## Usage

1. **Start the application**
   ```bash
   python app.py
   ```

2. **Access the web interface**
   - Open your browser and navigate to: `http://localhost:5000`

3. **Generate a legal memo**
   - Enter your legal query in the text area
   - Click "Generate Legal Memo"
   - Wait 1-2 minutes for the AI to analyze and generate the memo
   - Review the structured memo with issues, analysis, conclusions, and recommendations
   - Export the memo as a text file if needed

## Example Queries

Here are some example legal queries you can try:

- "What are the legal implications of terminating an employee for cause in California?"
- "Can a landlord evict a tenant without notice in New York? What are the requirements?"
- "What are the liability issues for a company using AI-generated content in marketing materials?"
- "What are the legal requirements for forming an LLC in Delaware?"
- "What remedies are available for breach of a commercial lease agreement?"

## API Endpoints

### `POST /api/generate-memo`
Generate a legal memo from a query.

**Request:**
```json
{
  "query": "Your legal question here"
}
```

**Response:**
```json
{
  "success": true,
  "memo": {
    "title": "Legal Memorandum: ...",
    "date": "2025-10-21",
    "issues": [...],
    "analysis": [...],
    "conclusion": "...",
    "recommendations": [...],
    "citations": [...]
  },
  "response_id": "resp_...",
  "annotations": [...]
}
```

### `GET /api/health`
Health check endpoint.

## Configuration

### GPT-5 Settings (in `app.py`)

The application uses these key GPT-5 parameters:

- **Model**: `gpt-5` - OpenAI's most advanced reasoning model
- **Reasoning Effort**: `high` - Maximum reasoning depth for complex legal analysis
- **Tools**: `web_search` - Enables real-time web search for current legal information
- **Structured Outputs**: JSON Schema ensures consistent memo format

You can adjust these in `app.py`:

```python
response = client.responses.create(
    model="gpt-5",
    reasoning={"effort": "high"},  # Can be: minimal, low, medium, high
    tools=[{"type": "web_search"}],
    text={"format": LEGAL_MEMO_SCHEMA}
)
```

## Legal Disclaimer

**IMPORTANT**: This tool provides AI-generated legal analysis for informational and educational purposes only. It does NOT constitute legal advice.

- Always consult with a qualified attorney for specific legal matters
- Do not rely solely on AI-generated content for legal decisions
- Verify all legal information and citations with authoritative sources
- Laws and regulations vary by jurisdiction and change over time

## Technical Details

### Token Usage and Costs

GPT-5 with high reasoning effort and web search may consume significant tokens:
- Input tokens: Your query + system instructions
- Reasoning tokens: Generated during analysis (not shown to user)
- Output tokens: The structured memo content
- Web search: Additional costs per search query

Check OpenAI's [pricing page](https://openai.com/api/pricing/) for current rates.

### Performance

- Generation time: Typically 1-2 minutes due to high reasoning effort
- The model performs multiple web searches for current information
- Reasoning tokens are used internally to plan the analysis
- Longer queries may take more time

### Error Handling

The application includes error handling for:
- Missing API keys
- Network failures
- API rate limits
- Invalid queries
- Malformed responses

## Troubleshooting

### "OPENAI_API_KEY not set" error
- Make sure you created a `.env` file with your API key
- Verify the API key is valid and has GPT-5 access

### "Failed to connect to server" error
- Check that Flask is running on port 5000
- Verify your firewall isn't blocking the connection

### Slow response times
- High reasoning effort takes 1-2 minutes (this is normal)
- Web search adds additional time
- Consider using `medium` reasoning for faster results (edit `app.py`)

### Rate limit errors
- OpenAI APIs have rate limits based on your tier
- Wait a few minutes before trying again
- Consider upgrading your OpenAI plan for higher limits

## Development

### Project Structure
```
lexplor_lawrato/
├── app.py                 # Flask backend application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .env                  # Your actual environment variables (not in git)
├── README.md             # This file
└── static/
    ├── index.html        # Main web interface
    ├── styles.css        # CSS styling
    └── script.js         # Frontend JavaScript
```

### Running in Production

For production deployment:

1. **Use a production WSGI server** (not Flask's built-in server):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Set environment variables**:
   ```bash
   export FLASK_ENV=production
   export FLASK_DEBUG=0
   ```

3. **Use a reverse proxy** (nginx, Apache) in front of the application

4. **Enable HTTPS** for secure communication

5. **Implement authentication** if needed

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

[Specify your license here]

## Support

For issues or questions:
- Open an issue on GitHub
- Check OpenAI's [documentation](https://platform.openai.com/docs)
- Review the [GPT-5 guide](https://platform.openai.com/docs/guides/gpt-5)

## Acknowledgments

- Built with [OpenAI GPT-5](https://openai.com/)
- Uses OpenAI's Responses API with Web Search
- Powered by Flask web framework
