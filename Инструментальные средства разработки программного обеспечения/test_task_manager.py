import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import task_manager as m

class TaskManagerTests(unittest.TestCase):
    def setUp(self):
        m.tasks.clear()
        m.next_id = 1
    def add(self, n):
        with redirect_stdout(StringIO()):
            for i in range(n): m.add_task('Задача '+str(i+1))
    def test_all_tasks_visible(self):
        self.add(3)
        out=StringIO()
        with redirect_stdout(out): m.list_tasks()
        self.assertEqual(out.getvalue().count('ID:'),3)
    def test_mark_by_id_after_delete(self):
        self.add(3)
        m.delete_task(1)
        m.mark_task_done(3)
        self.assertTrue(m.tasks[1]['done'])
        self.assertFalse(m.tasks[0]['done'])
    def test_missing_id(self):
        self.add(1)
        m.mark_task_done(99)
        self.assertFalse(m.tasks[0]['done'])
    def test_adjacent_completed(self):
        self.add(4)
        m.mark_task_done(1);m.mark_task_done(2)
        m.delete_completed_tasks()
        self.assertEqual([t['id'] for t in m.tasks],[3,4])
    def test_invalid_input_both_branches(self):
        for choice in ['3','4']:
            out=StringIO()
            with patch('builtins.input',side_effect=[choice,'abc','6']),redirect_stdout(out):m.main()
            self.assertIn('введите целое число',out.getvalue())
            self.assertIn('Выход.',out.getvalue())
    def test_logging(self):
        self.add(1)
        with self.assertLogs(level='INFO') as log:m.delete_task(1);m.delete_task(99)
        self.assertIn('INFO',log.output[0]);self.assertIn('ERROR',log.output[1])
    def test_ids_not_reused(self):
        self.add(3);m.delete_task(2);self.add(1)
        self.assertEqual([t['id'] for t in m.tasks],[1,3,4])
    def test_blank_title(self):
        m.add_task('   ')
        self.assertEqual(m.tasks,[])
if __name__=='__main__':unittest.main()
