import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.sync,
    pytest.mark.TestSyncSelecteAppliance
]
class TestSyncSelecteAppliance(unittest.TestCase):
    """
    Verify synchronize can be executed successfully for any appliance.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_syncSelecteAppliance(self):
        sync = Sync()
        menu = Menu()
        tree = DynaTree()
        audit = AuditlogsTab()
        apps = tree.getAppIPName()
        
        for aps in [[apps[0]], [apps[1]], apps]:
            self.step.genStep("Select '%s' from the tree" % apps)
            tree.disselect(tree.el['link tree_root'])
            for ap in aps:
                sel_app = ap[0] + " (" + ap[1] + ")"
                tree.select(sel_app)
                
            self.step.genStep("Open Resync dialog")
            menu.open(sync.menu_nav[0], sync.menu_nav[1])
            
            self.step.genStep("Verify the entry related to '%s' is dispalyed" % sel_app)
            exp_entries = []
            for ap in aps:
                exp_entries.append([ap[1], ap[0]])
            act_entries = sync.tb.data()
            assert_true(assertRecordsEqual(act_entries, exp_entries))
            
            self.step.genStep("Click button '%s' and verify synchronize dialog is concealed." % sync.el['button sync'])
            dlg = sync.be.icon(attr=sync.be.el['common_element']['icon main_dlg'])
            sync.be.button(ui_name=sync.el['button sync']).click(3)
            assert_false(dlg.is_displayed())
            
            self.step.genStep("Verify message '%s' is displayed." % sync.el['text resync_queue'])
            assert_true(sync.be.text(ui_name=sync.el['text resync_queue']).is_displayed())
            
            self.step.genStep('Open page audit log and verify a correct log is added for this synchronize.')
            menu.open(audit.menu_nav[0], audit.menu_nav[1])
            audit.be.inputbox(ui_name=audit.el['inputbox def_rec_count']).set(10)
            time.sleep(6)
            audit.be.button(ui_name=audit.el['button def_auto_refresh']).click(5)
            audit.be.button(ui_name=audit.el['button def_pause']).click(5)
            act_logs = audit.tb.data([audit.el['table user_name'], audit.el['table action'], audit.el['table task_status'], audit.el['table results'], audit.el['table completion']], True)
            hostname = [x[1] for x in aps]
            aps_name = '[' + ', '.join(sorted(hostname)) + ']'
            results = 'Synchronize: ' + aps_name
            exp_log = ['admin', 'Synchronize', 'COMPLETED', results, 'Success']
            assert_true(exp_log in act_logs)
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
