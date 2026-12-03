import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.vrrp,
    pytest.mark.test_vrrp_monitoruser,
    pytest.mark.monitoruser
]
class TestVRRPMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to VRRP page
    author: rwei
    """
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
        
    def test_vrrp_monitoruser(self):
        vrrp = VRRP()
        orig_tb = vrrp.tb.data()
        self.step.genStep('Click on button "%s" to add an entry.' % vrrp.el['button def_add'])
        vrrp.be.button(ui_name=vrrp.el['button def_add']).click()
        vrrp.tb.set(value={vrrp.el['table group_id']:random.randint(0,255), vrrp.el['table virtual_ip']:genIpAddr()})
        
        self.step.genStep('Click on button "%s" to save the changes.' % vrrp.el['button def_apply'])
        vrrp.be.button(ui_name=vrrp.el['button def_apply']).click()
        vrrp.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify msg "%s" is displayed.' % vrrp.be.el['common_element']['text no_permission'])
        assert_true(vrrp.be.text(ui_name=vrrp.be.el['common_element']['text no_permission']).is_displayed())
        
        self.step.genStep('Verify changes are not saved.')
        Sel().refresh()
        time.sleep(2)
        assert_true(assertRecordsEqual(orig_tb, vrrp.tb.data()))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
