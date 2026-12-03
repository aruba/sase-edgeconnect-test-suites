import pytest
from api.common.gms_dependency import *
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.scheduled_reboot_shutdown,
    pytest.mark.test_SrsDefView,
    pytest.mark.sanity_test
]
class TestSrsDefView(unittest.TestCase):
    """
    Verify the default view of "Scheduled Reboot/Shutdown" are right.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SrsDefView(self):
        self.step.genStep('Select all the appliances in the tree menu.')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        self.step.genStep('Click menu to open the schedule window.')
        menu = Menu()
        time.sleep(20)
        menu.open(menu.el['link administration'], menu.el['link mtn_scheduled_srs'])
        self.srs = srs = ScheduleRS()
        
        self.step.genStep('Verify the schedule window is popped out.')
        self.sche_dlg = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False)
        assert_true(self.sche_dlg.is_displayed())
        
        self.step.genStep("Verify all elements are displayed.")
        dlg_sec = self.sche_dlg.xpath
        for key,val in list(srs.be.dict_filter(srs.el,'def_').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            elmt = srs.be.auto_detect(element_type=key, ui_name=val, section=dlg_sec)
            assert_true(elmt.is_displayed())
            assert_true(elmt.is_enabled())
            
        self.step.genStep('Verify the talbe hearders are right.')
        assert_equal([srs.el['table hdr_ip_name']], srs.tb.header)
        
        self.step.genStep('Verify table contents are right.')
        exp_data = []
        for grp in tree.getGroups():
            exp_data.append([grp])
        assert_true(assertRecordsEqual(exp_data, srs.tb.data()))
        
        self.step.genStep('Verify the default operation is reboot.')
        rbx_reboot = srs.be.radiobutton(ui_name=srs.el['text def_operation'], num=1, section=dlg_sec)
        rbx_shut = srs.be.radiobutton(ui_name=srs.el['text def_operation'], num=2, section=dlg_sec)
        assert_true(rbx_reboot.value)
        assert_false(rbx_shut.value)
        elmts = [rbx_reboot, rbx_shut]
        for elmt in elmts:
            assert_equal(elmt.is_enabled() and elmt.is_displayed(), True)
        
        self.step.genStep('Verify checkboxes of switch partition and reboot clean are not selected.')
        cbx_sp = srs.be.checkbox(ui_name=srs.el['checkbox def_switch_partition'], section=dlg_sec)
        cbx_rc = srs.be.checkbox(ui_name=srs.el['checkbox def_reboot_clean'], section=dlg_sec)
        assert_false(cbx_sp.value)
        assert_false(cbx_rc.value)
        
        self.step.genStep('Verify format of start time is right.')
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        rdf = re.compile('\d{2,2}-\w{3,3}-\d{2,2} \d{2,2}:\d{2,2}')
        start_date = ipb_start.value
        match_result = rdf.match(start_date)
        if match_result != None:
            assert_equal(match_result.group(), start_date)
        else:
            assert_true(False, ('The date format is wrong, the data is "%s".' % start_date))
            
    def tearDown(self):
        try:
            self.srs.be.button(ui_name=self.srs.el['button def_cancel'], section=self.sche_dlg.xpath).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
