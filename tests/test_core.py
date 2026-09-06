import unittest
from learning_review_planner.__main__ import schedule
class Tests(unittest.TestCase):
 def test_success_grows_and_failure_resets(self):
  self.assertGreater(schedule(3,2.5,5)[0],3); self.assertEqual(schedule(20,2.5,1)[0],1)
if __name__=="__main__": unittest.main()
