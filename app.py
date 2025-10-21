"""
Legal Memo Generator - Backend API
Uses GPT-5 with web search and high reasoning effort to generate legal memos
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from openai import OpenAI
import os
import json
from datetime import datetime

app = Flask(__name__, static_folder='static')
CORS(app)

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Define the legal memo structure using structured outputs
LEGAL_MEMO_SCHEMA = {
    "type": "json_schema",
    "name": "legal_memo",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "Title of the legal memo"
            },
            "date": {
                "type": "string",
                "description": "Date of the memo"
            },
            "issues": {
                "type": "array",
                "description": "Legal issues identified in the query",
                "items": {
                    "type": "object",
                    "properties": {
                        "issue_number": {
                            "type": "number",
                            "description": "Issue number"
                        },
                        "description": {
                            "type": "string",
                            "description": "Description of the legal issue"
                        }
                    },
                    "required": ["issue_number", "description"],
                    "additionalProperties": False
                }
            },
            "analysis": {
                "type": "array",
                "description": "Detailed analysis and discussion for each issue",
                "items": {
                    "type": "object",
                    "properties": {
                        "issue_number": {
                            "type": "number",
                            "description": "Reference to issue number"
                        },
                        "legal_framework": {
                            "type": "string",
                            "description": "Applicable laws, statutes, and precedents"
                        },
                        "application": {
                            "type": "string",
                            "description": "Application of law to the facts"
                        },
                        "discussion": {
                            "type": "string",
                            "description": "Detailed discussion and reasoning"
                        }
                    },
                    "required": ["issue_number", "legal_framework", "application", "discussion"],
                    "additionalProperties": False
                }
            },
            "conclusion": {
                "type": "string",
                "description": "Overall conclusion based on the analysis"
            },
            "recommendations": {
                "type": "array",
                "description": "Practical recommendations",
                "items": {
                    "type": "object",
                    "properties": {
                        "recommendation_number": {
                            "type": "number",
                            "description": "Recommendation number"
                        },
                        "description": {
                            "type": "string",
                            "description": "Specific recommendation"
                        },
                        "priority": {
                            "type": "string",
                            "description": "Priority level",
                            "enum": ["high", "medium", "low"]
                        }
                    },
                    "required": ["recommendation_number", "description", "priority"],
                    "additionalProperties": False
                }
            },
            "citations": {
                "type": "array",
                "description": "Sources and citations used in the analysis",
                "items": {
                    "type": "object",
                    "properties": {
                        "citation_number": {
                            "type": "number",
                            "description": "Citation number"
                        },
                        "source": {
                            "type": "string",
                            "description": "Source of the citation"
                        }
                    },
                    "required": ["citation_number", "source"],
                    "additionalProperties": False
                }
            }
        },
        "required": ["title", "date", "issues", "analysis", "conclusion", "recommendations", "citations"],
        "additionalProperties": False
    }
}


@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('static', 'index.html')


@app.route('/api/generate-memo', methods=['POST'])
def generate_memo():
    """
    Generate a legal memo based on user query

    Expected JSON payload:
    {
        "query": "user's legal query"
    }
    """
    try:
        data = request.get_json()

        if not data or 'query' not in data:
            return jsonify({"error": "No query provided"}), 400

        user_query = data['query']

        # System instructions for the legal memo
        instructions = """You are an expert legal analyst tasked with drafting comprehensive legal memos.

Your role is to:
1. Identify all relevant legal issues in the query
2. Conduct thorough legal research using web search
3. Analyze applicable laws, statutes, regulations, and case precedents
4. Apply the legal framework to the specific facts presented
5. Provide detailed discussion and reasoning
6. Reach well-reasoned conclusions
7. Offer practical, actionable recommendations

Guidelines:
- Use web search to find the most current and relevant legal information
- Cite all sources appropriately
- Consider multiple perspectives and potential counterarguments
- Be thorough but clear and concise
- Prioritize recommendations by importance
- Ensure all legal analysis is accurate and up-to-date
- Format the output as a structured legal memo"""

        # Create response with GPT-5, web search, and high reasoning effort
        response = client.responses.create(
            model="gpt-5",
            reasoning={"effort": "high"},
            instructions=instructions,
            input=f"Please draft a comprehensive legal memo for the following query:\n\n{user_query}",
            tools=[{"type": "web_search"}],
            text={"format": LEGAL_MEMO_SCHEMA},
            store=True
        )

        # Extract the structured output
        memo_text = response.output_text
        memo_json = json.loads(memo_text)

        # Add current date if not provided
        if not memo_json.get('date'):
            memo_json['date'] = datetime.now().strftime("%Y-%m-%d")

        # Extract annotations (citations from web search)
        annotations = []
        for item in response.output:
            if item.type == "message" and hasattr(item, 'content'):
                for content_item in item.content:
                    if hasattr(content_item, 'annotations'):
                        annotations.extend(content_item.annotations)

        # Return the structured memo with metadata
        return jsonify({
            "success": True,
            "memo": memo_json,
            "response_id": response.id,
            "annotations": [
                {
                    "type": ann.type,
                    "url": getattr(ann, 'url', None),
                    "title": getattr(ann, 'title', None)
                }
                for ann in annotations
            ]
        })

    except Exception as e:
        print(f"Error generating memo: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "legal-memo-generator"})


if __name__ == '__main__':
    # Check if API key is set
    if not os.environ.get("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY environment variable not set!")

    app.run(debug=True, host='0.0.0.0', port=5000)
