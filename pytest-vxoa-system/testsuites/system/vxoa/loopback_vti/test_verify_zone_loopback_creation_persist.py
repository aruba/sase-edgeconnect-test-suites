import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback,
    pytest.mark.test_verify_zone_loopback_creation_persist
]
class TestVerifyZoneLoopbackCreationPersist(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52949: Zone_vti_003 Verify assignment of zones to loopback interfaces and config is persistent across reboot
    author: ytan
    """
    def init(self):
        pass

    def test_verify_zone_loopback_creation_persist(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Associate the Firewall Zone to Loopback interface and apply the config")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "WAN_Zone"}})
        time.sleep(20)

        self.createLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'), zone=1)
        time.sleep(2)
        self.verifyLoopbackInterface(self.spsessions[0], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'))

        ret = self.verifyZone(self.spsessions[0], name="lo1", ip=(lab_credentials.get('ip_0013')), zone=1)
        assert_true(ret, "No expect output for zone configuration.")

        self.step.genStep("Save the configuration and reboot the appliance")
        self.reboot(index=0)

        self.step.genStep("Modify the loopback config and associate a different zone from the earlier configured one and apply changes.")
        time.sleep(10)
        ret = self.verifyZone(self.spsessions[0], name="lo1", ip=(lab_credentials.get('ip_0013')), zone=1)
        assert_true(ret, "No expect output for zone configuration after rebooted.")

        self.step.genStep("Change loopback from zone 1 to zone 2 and verify it successful.")
        self.createLoopbackInterfaceRestAPI(self.sps[0], local_ip=(lab_credentials.get('ip_0013')), loopback_interface="lo1", zone=2)
        time.sleep(2)
        ret = self.verifyZone(self.spsessions[0], name="lo1", ip=(lab_credentials.get('ip_0013')), zone=2)
        assert_true(ret, "No expect output for zone configuration.")

        self.step.genStep("Reload appliance for loop 2")
        self.reboot(index=0)

        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        ret = self.verifyZone(self.spsessions[0], name="lo1", ip=(lab_credentials.get('ip_0013')), zone=2)
        assert_true(ret, "No expect output for zone configuration after rebooted for 2nd times.")

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[0], interface_name='lo1')
            self.addFirewallZoneByRest(zones={})
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

