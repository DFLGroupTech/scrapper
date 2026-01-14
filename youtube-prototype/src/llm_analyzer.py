
import os
import json
import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI
import yaml

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMAnalyzer:
    def __init__(self, config_path: str = None):
        if config_path is None:
             # Resolve relative to this file: ../../config/settings.yaml
             base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
             config_path = os.path.join(base_dir, 'config', 'settings.yaml')
             
        self.config = self._load_config(config_path)
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set.")
        self.client = OpenAI(api_key=self.api_key)
        
    def _load_config(self, path: str) -> Dict[str, Any]:
        """Loads configuration from YAML file."""
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise

    def analyze_transcript(self, transcript: str, leader_name: str) -> List[Dict[str, Any]]:
        """
        Sends the transcript to OpenAI to extract quotes and insights.
        """
        if not transcript:
            return []

        # Truncate transcript if it's too long (simple character limit for prototype)
        # In production, use tiktoken for accurate token counting
        max_chars = 15000 
        truncated_transcript = transcript[:max_chars]

        system_prompt = f"""
        You are a cyber security research analyst. 
        Your task is to analyze the provided transcript of a video featuring {leader_name}.
        
        Extract distinct, impactful **Direct Quotes** and **Strategic Predictions** made by {leader_name} specifically about:
        - Cyber Security trends
        - AI implications in security
        - Ransomware or Threats
        - Leadership advice
        
        CRITICAL INSTRUCTIONS:
        1. IGNORE host introductions, advertisements, or generic pleasantries.
        2. Ensure the quote is ACTUALLY said by {leader_name} and NOT the interviewer.
        3. If no relevant quotes are found, return an empty list.
        4. Output MUST be valid JSON.
        
        JSON Schema:
        [
          {{
            "quote": "The exact quote text...",
            "topic": "One word topic (e.g. AI, Governance, Threats)",
            "sentiment": "positive/neutral/negative/warning",
            "context": "Brief context of the quote"
          }}
        ]
        """

        try:
            response = self.client.chat.completions.create(
                model=self.config['llm']['model'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"TRANSCRIPT:\n{truncated_transcript}"}
                ],
                temperature=self.config['llm']['temperature'],
                max_tokens=self.config['llm']['max_tokens'],
                response_format={"type": "json_object"} # Ensure JSON output
            )

            content = response.choices[0].message.content
            
            # Parse JSON
            data = json.loads(content)
            
            # OpenAI sometimes wraps list in a key like "quotes" even if asked for list
            if isinstance(data, dict):
                # Try to find a list value
                for key, value in data.items():
                    if isinstance(value, list):
                        return value
                return [] # Fallback
            elif isinstance(data, list):
                return data
            else:
                return []

        except Exception as e:
            logger.error(f"LLM Analysis failed: {e}")
            return []

if __name__ == "__main__":
    # Smoke Test (Mock data)
    try:
        # NOTE: Set OPENAI_API_KEY before running
        analyzer = LLMAnalyzer()
        mock_transcript = "In terms of cyber security, I believe AI is a double-edged sword. While it helps defenders, attackers are using it to automate phishing found Vishal Salvi."
        results = analyzer.analyze_transcript(mock_transcript, "Vishal Salvi")
        print(json.dumps(results, indent=2))
    except Exception as e:
        print(f"Smoke test failed: {e}")
