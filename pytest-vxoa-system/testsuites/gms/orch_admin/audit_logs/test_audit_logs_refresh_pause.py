import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.auditlogs,
    pytest.mark.test_auditlogs_tab_refresh_pause
]

class TestAuditlogstabRefreshPause(unittest.TestCase):
    """
    Verify button refresh and pause works correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_AuditlogstabRefreshPause(self):
        self.step.genStep('Open page of audit log.')
        alt = AuditlogsTab()
        menu = Menu()
        menu.open(alt.menu_nav[0],alt.menu_nav[1])
        
        self.step.genStep('Set the record count to 2.')
        wait_time = 7
        ipb_rc = alt.be.inputbox(ui_name=alt.el['inputbox def_rec_count'])
        ipb_rc.set(2)
        
        self.step.genStep('Verify the button "%s" is selected, and button "%s" is not selected.' % (alt.el['button def_auto_refresh'], alt.el['button def_pause']))
        btn_ref = alt.be.button(ui_name=alt.el['button def_auto_refresh'])
        btn_pause = alt.be.button(ui_name=alt.el['button def_pause'])
        assert_false(alt.be.el['common_element']['icon active_status'] in  btn_pause.attr_class)
        assert_true(alt.be.el['common_element']['icon active_status'] in  btn_ref.attr_class)
        
        self.step.genStep('Wait %s seconds and verify the page is refreshed and only 2 records are displayed.' %  wait_time)
        time.sleep(wait_time)
        btn_pause.click(0.5)
        assert_equal(2, len(alt.tb.data()))
        
        self.step.genStep('Click button pause and set the record count as 3.')
        ipb_rc.set(3)
        
        self.step.genStep('Verify button "%s" is selected, and button "%s" is not selected.' % (alt.el['button def_pause'], alt.el['button def_auto_refresh']))
        assert_true(alt.be.el['common_element']['icon active_status'] in  btn_pause.attr_class)
        assert_false(alt.be.el['common_element']['icon active_status'] in  btn_ref.attr_class)
        
        self.step.genStep('Wait %s seconds and verify the page is not refreshed and still only 2 records are displayed.' % wait_time)
        time.sleep(wait_time)
        assert_equal(2, len(alt.tb.data()))
        
        self.step.genStep('Click button refresh and wait %s seconds.' % wait_time)
        btn_ref.click(wait_time)
        
        self.step.genStep('Verify table is refreshed and 3 records are displayed.')
        btn_pause.click(0.5)
        assert_equal(3, len(alt.tb.data()))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
