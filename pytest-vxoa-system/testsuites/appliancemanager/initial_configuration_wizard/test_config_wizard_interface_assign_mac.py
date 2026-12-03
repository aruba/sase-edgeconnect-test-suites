import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awavx,
    pytest.mark.awart,
    pytest.mark.test_config_wizard_interface_assign_mac
]
class TestConfigWizardInterfaceAssignMac(unittest.TestCase):
    """
    VXOA-50728:Verify one MAC can be only assigned to one interface.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_interface_assign_mac(self):
        icw = InitConfWizard()
        self.el_section = icw.be.icon(attr=icw.el['icon sec_wizard_dlg']).xpath
        un_assign = 'Unassigned'
        network_info = applianceGetByIndex(RestURL.NETWORK_INTERFACES, icw.test_app)
        intf_macs = applianceGetByIndex(RestURL.INTERFACES, icw.test_app)[5]['dynamic']['macAssignments']
        release_mac = [un_assign]
        intf_unassigned = None
        for intf in intf_macs:
            icw.tb.select(intf, icw.el['table mac'], 1)
            mac_options = icw.be.select().options
            self.step.genStep('Verify the release MAC can be reused for other interface.')
            assert_true(set(release_mac).issubset(set(mac_options)))
            if intf_macs[intf] != '':
                self.step.genStep('Remove MAC "{}" for interface "{}".'.format(intf_macs[intf], intf))
                icw.tb.set(intf, {icw.el['table mac']: 'Unassigned'})
                release_mac.append(intf_macs[intf])
            else:
                if not intf_unassigned:
                    intf_unassigned = intf

        for intf in intf_macs:
            icw.tb.select(intf, icw.el['table mac'], 1)
            mac_options = icw.be.select().options
            self.step.genStep('Verify the MAC used can not be selected for other interface.')
            assert_true(set(release_mac).issubset(set(mac_options)))
            if intf_macs[intf] != '':
                self.step.genStep('Assign MAC "{}" to interface "{}".'.format(intf_macs[intf], intf))
                icw.tb.set(intf, {icw.el['table mac']: intf_macs[intf]})
                release_mac.remove(intf_macs[intf])

        self.step.genStep('Click MAC for interface "{}".'.format(intf_unassigned))
        icw.tb.select(intf_unassigned, icw.el['table mac'], 1)
        mac_options = icw.be.select().options
        avail_mac = network_info['availMACs']
        if avail_mac == []:
            self.step.genStep('Verify no MAC can be assigned to it.')
            assert_equal(mac_options, [un_assign])
        else:
            self.step.genStep('Verify all valid MACs are showed in the options.')
            assert_equal(sorted(mac_options), sorted([un_assign]+avail_mac))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()