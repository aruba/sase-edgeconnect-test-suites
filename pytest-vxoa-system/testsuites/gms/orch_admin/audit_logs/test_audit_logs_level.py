import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.auditlogs,
    pytest.mark.test_audit_logs_level
]

class TestAuditlogstabLogLevel(unittest.TestCase):
    """
    Verify selector log level works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_AuditlogstabLogLevel(self):
        self.step.genStep('Open page of audit log.')
        alt = AuditlogsTab()
        menu = Menu()
        menu.open(alt.menu_nav[0],alt.menu_nav[1])
        
        self.step.genStep('Get all log levles.')
        slt_ll = alt.be.select(ui_name=alt.el['select def_log_level'])
        lvls = slt_ll.options
        
        self.step.genStep('Set the record count to 10000.')
        alt.be.inputbox(ui_name=alt.el['inputbox def_rec_count']).set(10000)
        time.sleep(10)
        alt.be.button(ui_name=alt.el['button def_pause']).click(1)
        
        lvl_num = []
        for lvl in lvls:
            self.step.genStep('Set log level to "%s".' % lvl)
            slt_ll.set(lvl)
            time.sleep(5)
            self.step.genStep('Get the number of this level.')
            lvl_num.append(int(re.match('\d+', alt.be.icon(attr=alt.el['icon total_sum']).text).group()))
            
        self.step.genStep('Verify the level number are correct.')
        for i in range(0,len(lvl_num)-1):
            assert_true(lvl_num[i] >= lvl_num[i+1])

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
