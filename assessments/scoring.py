from django.db.models import Avg


class NeuroScoreCalculator:
    """Scoring engine for neurological assessments"""
    
    # Reaction Time Thresholds (seconds)
    RT_NORMAL = 0.6
    RT_SLOW = 1.0
    
    # Speech Latency Thresholds (seconds)
    SL_NORMAL = 1.0
    SL_DELAYED = 2.0
    
    # Gait Cadence Thresholds (steps/min)
    GAIT_NORMAL_LOW = 100
    GAIT_NORMAL_HIGH = 130
    GAIT_SLOW = 70
    
    # Memory Latency Thresholds (seconds)
    MEMORY_FAST = 2.0
    MEMORY_SLOW = 3.0
    
    # Facial Symmetry Thresholds (%)
    FACIAL_NORMAL = 85
    FACIAL_MODERATE = 60
    
    def calculate_reaction_time_score(self, avg_time):
        """Calculate reaction time score (0-100)"""
        if avg_time is None or avg_time <= 0:
            return 0
        
        if avg_time <= self.RT_NORMAL:
            return 100
        elif avg_time <= self.RT_SLOW:
            # Linear interpolation between 100 (0.6s) and 50 (1.0s)
            return 100 - ((avg_time - self.RT_NORMAL) / (self.RT_SLOW - self.RT_NORMAL)) * 50
        else:
            # Linear interpolation between 50 (1.0s) and 0 (>1.5s)
            return max(0, 50 - ((avg_time - self.RT_SLOW) / 0.5) * 50)
    
    def calculate_speech_latency_score(self, avg_latency):
        """Calculate speech latency score (0-100)"""
        if avg_latency is None or avg_latency <= 0:
            return 0
        
        if avg_latency <= self.SL_NORMAL:
            return 100
        elif avg_latency <= self.SL_DELAYED:
            # Linear interpolation between 100 (1.0s) and 50 (2.0s)
            return 100 - ((avg_latency - self.SL_NORMAL) / (self.SL_DELAYED - self.SL_NORMAL)) * 50
        else:
            # Linear interpolation between 50 (2.0s) and 0 (>3.0s)
            return max(0, 50 - ((avg_latency - self.SL_DELAYED) / 1.0) * 50)
    
    def calculate_gait_score(self, cadence):
        """Calculate gait score (0-100)"""
        if cadence is None or cadence <= 0:
            return 0
        
        if self.GAIT_NORMAL_LOW <= cadence <= self.GAIT_NORMAL_HIGH:
            return 100
        elif cadence < self.GAIT_NORMAL_LOW:
            # Below normal range
            if cadence >= self.GAIT_SLOW:
                # Between 70 and 100
                return 50 + ((cadence - self.GAIT_SLOW) / (self.GAIT_NORMAL_LOW - self.GAIT_SLOW)) * 50
            else:
                # Below 70
                return max(0, (cadence / self.GAIT_SLOW) * 50)
        else:
            # Above normal range
            return max(0, 100 - ((cadence - self.GAIT_NORMAL_HIGH) / 50) * 50)
    
    def calculate_memory_score(self, is_correct, latency):
        """Calculate memory score (0-100)"""
        if not is_correct:
            return 0
        
        if latency is None or latency <= 0:
            return 0
        
        if latency <= self.MEMORY_FAST:
            return 100
        elif latency <= self.MEMORY_SLOW:
            # Linear interpolation: 100 at 2s, 70 at 3s
            return 100 - ((latency - self.MEMORY_FAST) / (self.MEMORY_SLOW - self.MEMORY_FAST)) * 30
        else:
            return 70
    
    def calculate_facial_symmetry_score(self, symmetry_percent):
        """Facial symmetry score already comes from ML model (0-100)"""
        if symmetry_percent is None:
            return 0
        return max(0, min(100, symmetry_percent))
    
    def calculate_neuro_score(self, rt_score, sl_score, gait_score, memory_score, facial_score):
        """Calculate weighted overall neuro score (0-100)
        
        Weights:
        - Reaction Time: 25%
        - Speech Latency: 20%
        - Gait: 20%
        - Memory: 20%
        - Facial: 15%
        """
        weighted_score = (
            rt_score * 0.25 +
            sl_score * 0.20 +
            gait_score * 0.20 +
            memory_score * 0.20 +
            facial_score * 0.15
        )
        
        return min(100, max(0, weighted_score))
    
    def determine_status(self, neuro_score):
        """Determine status category based on score"""
        if neuro_score >= 90:
            return 'NORMAL'
        elif neuro_score >= 50:
            return 'MONITOR'
        elif neuro_score >= 30:
            return 'CHANGE'
        else:
            return 'REFER'
    
    def calculate_baseline(self, patient):
        """Calculate baseline from first 3 assessments"""
        from assessments.models import Assessment
        
        assessments = Assessment.objects.filter(patient=patient).order_by('assessment_date')[:3]
        
        if not assessments:
            return {}
        
        baseline_data = {
            'avg_reaction_time': assessments.aggregate(Avg('reaction_time_avg'))['reaction_time_avg__avg'] or 0,
            'avg_speech_latency': assessments.aggregate(Avg('speech_latency_avg'))['speech_latency_avg__avg'] or 0,
            'avg_gait_cadence': assessments.aggregate(Avg('gait_cadence'))['gait_cadence__avg'] or 0,
            'avg_memory_score': assessments.aggregate(Avg('memory_score'))['memory_score__avg'] or 0,
            'avg_facial_symmetry': assessments.aggregate(Avg('facial_symmetry_score'))['facial_symmetry_score__avg'] or 0,
        }
        
        return baseline_data
    
    def calculate_deviation(self, assessment, baseline):
        """Calculate % deviation from baseline"""
        deviations = []
        
        # Reaction time deviation (lower is better, but direction matters)
        if baseline.avg_reaction_time > 0 and assessment.reaction_time_avg:
            rt_dev = abs(assessment.reaction_time_avg - baseline.avg_reaction_time) / baseline.avg_reaction_time * 100
            deviations.append(rt_dev)
        
        # Speech latency deviation
        if baseline.avg_speech_latency > 0 and assessment.speech_latency_avg:
            sl_dev = abs(assessment.speech_latency_avg - baseline.avg_speech_latency) / baseline.avg_speech_latency * 100
            deviations.append(sl_dev)
        
        # Gait cadence deviation
        if baseline.avg_gait_cadence > 0 and assessment.gait_cadence:
            gait_dev = abs(assessment.gait_cadence - baseline.avg_gait_cadence) / baseline.avg_gait_cadence * 100
            deviations.append(gait_dev)
        
        # Memory score deviation
        if baseline.avg_memory_score > 0 and assessment.memory_score > 0:
            mem_dev = abs(assessment.memory_score - baseline.avg_memory_score) / baseline.avg_memory_score * 100
            deviations.append(mem_dev)
        
        # Facial symmetry deviation
        if baseline.avg_facial_symmetry > 0 and assessment.facial_symmetry_score:
            facial_dev = abs(assessment.facial_symmetry_score - baseline.avg_facial_symmetry) / baseline.avg_facial_symmetry * 100
            deviations.append(facial_dev)
        
        if not deviations:
            return 0
        
        return sum(deviations) / len(deviations)
