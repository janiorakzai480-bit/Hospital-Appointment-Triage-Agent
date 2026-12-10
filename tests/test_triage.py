import unittest
from src.triage import assess_symptoms

class TriageTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(assess_symptoms('')['urgency'],'UNCERTAIN')
    def test_department_routing(self):
        self.assertEqual(assess_symptoms('skin rash and itching')['department'],'Dermatology')
    def test_emergency_warning(self):
        self.assertEqual(assess_symptoms('I have severe chest pain')['urgency'],'EMERGENCY_WARNING')
    def test_negated_warning_not_auto_triggered(self):
        self.assertNotEqual(assess_symptoms('I do not have severe chest pain')['urgency'],'EMERGENCY_WARNING')

if __name__ == '__main__': unittest.main()
