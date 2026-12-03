import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p2_01_licensingadv_plus_from_app
]
class TestP201LicensingAdvPlusFromAPP(unittest.TestCase):
    """
    GMS-10436 Enable Plus License from Appliance
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_P201LicensingAdvPlusFromAPP(self):
        lic = AdminLicense()
        self.step.genStep('Verify Plus before enabling')
        ec_type = lic.be.select(ui_name=lic.el['select ec_type'], section=lic.el['text def_registration'], ignore_hidden=True)
        assert_equal('Base',ec_type.value)
        self.step.genStep('Enable Plus and verify')
        ec_type.set('Base + Plus')
        ec_plus = lic.be.icon(attr=lic.el['icon ec_plus_text'], ignore_hidden=True).text
        assert_equal(lic.el['text no_ec_lic'], ec_plus)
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
        self.step.genStep('Verify Plus License')
        assert_equal('Base + Plus',ec_type.value)
        ec_plus = lic.be.icon(attr=lic.el['icon ec_plus_text'], ignore_hidden=True).text
        assert_equal(lic.el['text ec_plus_yes'], ec_plus)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
