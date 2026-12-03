import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awavx,
    pytest.mark.awart,
    pytest.mark.test_config_wizard_show_interface_mac
]
class TestConfigWizardShowInterfaceMac(unittest.TestCase):
    """
    VXOA-50726:Verify MAC address table can show correct interfaces and MACs for them.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_show_interface_mac(self):
        icw = InitConfWizard()
        self.el_section = icw.be.icon(attr=icw.el['icon sec_wizard_dlg']).xpath

        self.step.genStep("Verify all interfaces are showed and MACs for them are right.")
        if_info = applianceGetByIndex(RestURL.NETWORK_INTERFACES, icw.test_app)['ifInfo']
        if_info = applianceGetByIndex(RestURL.INTERFACES, icw.test_app)[5]['dynamic']['macAssignments']
        if_macs = [[x, if_info[x] if if_info[x] != '' else 'Unassigned'] for x in if_info]
        tb_dt = icw.tb.data()
        assert_equal(sorted(if_macs), sorted(tb_dt))

        self.step.genStep('Verify all valid MACs can be showed.')
        valid_macs = applianceGetByIndex(RestURL.INTERFACES, icw.test_app)[5]['dynamic']['allMacs']
        macs_showed = [x[1] for x in if_macs if x[1] != 'Unassigned']
        icw.tb.select(1, icw.el['table mac'], 1)
        mac_options = icw.be.select().options
        cur_value = tb_dt[0][1]
        mac_options.remove(cur_value)
        if cur_value != 'Unassigned':
            mac_options.remove('Unassigned')
        if mac_options:
            macs_showed += mac_options
        assert_equal(sorted(valid_macs), sorted(macs_showed))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()