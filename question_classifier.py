# question_classifier.py
import re
import jieba
from typing import Dict, Any, Tuple
from collections import defaultdict


class QuestionClassifier:
    def __init__(self):
        self.categories = [
            'alarm_code_query', 'fault_analysis', 'parameter_query',
            'maintenance_guide', 'component_info', 'case_retrieval', 'other'
        ]

    def preprocess(self, text: str) -> Dict[str, Any]:
        """文本预处理"""
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()

        tokens = list(jieba.cut(text))
        keywords = self.extract_keywords(text)

        return {
            'cleaned_text': text,
            'tokens': tokens,
            'keywords': keywords
        }

    def extract_keywords(self, text: str) -> Dict[str, list]:
        """提取领域关键词"""
        patterns = {
            'alarm_code': r'ALM\d+|PS\d+|报警\d+',
            'system': r'FANUC|SIEMENS|三菱|发那科|西门子',
            'component': r'伺服|主轴|电机|编码器|驱动器|电源|PLC|I/O',
            'symptom': r'不转|振动|过热|报警|死机|超程|精度差|爬行|异响'
        }

        keywords = {}
        for key, pattern in patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                keywords[key] = matches

        return keywords

    def classify(self, question: str) -> Dict[str, Any]:
        """问题分类"""
        preprocessed = self.preprocess(question)
        category, confidence = self.rule_based_classify(question, preprocessed['keywords'])

        return {
            'category': category,
            'confidence': confidence,
            'preprocessed': preprocessed
        }

    def rule_based_classify(self, question: str, keywords: Dict) -> Tuple[str, float]:
        """基于规则的分类"""
        scores = defaultdict(float)

        if keywords.get('alarm_code'):
            scores['alarm_code_query'] += 0.8
        if re.search(r'报警|ALM|PS', question):
            scores['alarm_code_query'] += 0.3

        if keywords.get('symptom') or re.search(r'故障|维修|修理|怎么办', question):
            scores['fault_analysis'] += 0.7

        if re.search(r'参数|PRM|MD|设置', question):
            scores['parameter_query'] += 0.6

        if re.search(r'案例|例子|类似|经验', question):
            scores['case_retrieval'] += 0.5

        if not scores:
            return 'other', 0.5

        best_category = max(scores.items(), key=lambda x: x[1])
        return best_category[0], min(1.0, best_category[1])