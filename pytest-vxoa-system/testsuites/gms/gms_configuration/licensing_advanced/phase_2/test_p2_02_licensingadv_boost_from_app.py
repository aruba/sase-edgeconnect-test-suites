import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p2_02_licensingadv_boost_from_app
]
class TestP202LicensingAdvBoostFromAPP(unittest.TestCase):
    """
    GMS-10437 Enable Boost License from Appliance
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_P202LicensingAdvBoostFromAPP(self):
        lic = AdminLicense()
        self.step.genStep('Verify Boost before enabling')
        boost_checkbox = lic.be.checkbox(ui_name=lic.el['checkbox ec_boost'], section=lic.el['text def_registration'], ignore_hidden=True)
        assert_false(boost_checkbox.value)
        self.step.genStep('Enable Boost and verify')
        boost_checkbox.set(True)
        boost_bw = lic.be.inputbox(ui_name=lic.el['inputbox ec_boost'], section=lic.el['text def_registration'], ignore_hidden=True).set(200000)
        ec_boost = lic.be.icon(attr=lic.el['icon ec_boost_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_ec_lic'], ec_boost)
        self.step.genStep('Click apply button')
        lic.be.button(ui_name=lic.el['button def_apply']).click(3)
        lic.waitWaitingDialogInvisiable()
        time.sleep(10)
        portal = PortalRest()
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        self.step.genStep('Click refresh button')
        lic.be.button(ui_name=lic.el['button refresh']).click(1)
        lic.waitWaitingDialogInvisiable()
        time.sleep(10)
        self.step.genStep('Verify Boost License')
        assert_true(boost_checkbox.value)
        ec_boost = lic.be.icon(attr=lic.el['icon ec_boost_text'], ignore_hidden=True).text
        assert_equal(lic.el['text ec_boost_yes'] % 200000, ec_boost)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
