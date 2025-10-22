"""
AI-powered content curation
"""
import os
import json
from typing import Dict, List
import asyncio

from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()


class AIcurator:
    """AI curator for evaluating and summarizing content"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.interests = config.get('interests', {})
        self.curation_settings = config.get('curation', {})
        
        # Initialize OpenAI client
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set in environment")
        
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = os.getenv('AI_MODEL', 'gpt-4-turbo-preview')
    
    def build_interests_context(self) -> str:
        """Build context string from user interests"""
        topics = self.interests.get('topics', [])
        high_priority = self.interests.get('keywords', {}).get('high_priority', [])
        exclude = self.interests.get('exclude', [])
        
        context = f"""
User Interests:
- Topics: {', '.join(topics)}
- High priority keywords: {', '.join(high_priority)}
- Exclude: {', '.join(exclude)}
"""
        return context.strip()
    
    async def curate_article(self, article: Dict) -> Dict:
        """
        Evaluate article relevance and generate summary
        
        Returns:
            {
                'relevance_score': float (0-100),
                'summary': str,
                'key_takeaways': str (JSON list),
                'topics': str (JSON list)
            }
        """
        title = article.get('title', '')
        url = article.get('url', '')
        
        # Build prompt
        interests_context = self.build_interests_context()
        
        prompt = f"""You are a personal content curator. Analyze this article and determine its relevance.

{interests_context}

Article:
Title: {title}
URL: {url}

Tasks:
1. Rate relevance (0-100) based on the user's interests
2. If relevant, write a concise 2-3 sentence summary
3. Extract 2-3 key takeaways (if relevant)
4. Identify main topics

Respond in JSON format:
{{
    "relevance_score": 85,
    "summary": "Brief summary here...",
    "key_takeaways": ["Point 1", "Point 2", "Point 3"],
    "topics": ["topic1", "topic2"]
}}

Be critical - only rate highly if truly relevant and valuable."""

        try:
            # Call OpenAI API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful content curator. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            # Parse response
            content = response.choices[0].message.content
            result = json.loads(content)
            
            # Convert lists to JSON strings for storage
            result['key_takeaways'] = json.dumps(result.get('key_takeaways', []))
            result['topics'] = json.dumps(result.get('topics', []))
            
            return result
            
        except Exception as e:
            print(f"⚠️  AI curation error: {e}")
            # Return default values on error
            return {
                'relevance_score': 50,
                'summary': None,
                'key_takeaways': json.dumps([]),
                'topics': json.dumps([])
            }
    
    async def batch_curate(self, articles: List[Dict]) -> List[Dict]:
        """Curate multiple articles concurrently"""
        tasks = [self.curate_article(article) for article in articles]
        results = await asyncio.gather(*tasks)
        return results

