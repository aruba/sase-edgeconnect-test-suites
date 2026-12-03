import pytest
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_020_reboot_appliance_verify_ra_config_persistent
]
class Test020RebootApplianceVerifyRaConfigPersistent(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78640: Reboot the appliance and verify that RA config is persistent.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Verify that RA process started and Appliance sending RA Message to Host.
        3. Reboot the appliance.
        4. Verify that RA process started and Appliance sending RA Message to Host after appliance reboot.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_020_reboot_appliance_verify_ra_config_persistent(self):
        self.SystemVxoaIPv6RaTemp()

    def after(self):
        self.step.genStep("Reboot the appliance %s." % self.spb['name'])
        self.spb_sess.execute('write memory', timeout=60)
        self.spb_sess.execute('reboot', timeout=60)
        session.waitForAppliancesToReboot([self.spb_sess], final_wait=90)
        self.allspsessions.remove(self.spb_sess)
        self.spb_sess.close()

        self.step.genStep("Regain appliance session %s." % self.spb['name'])
        app_sess = ApplianceSession(self.spb)
        self.spb_sess = self.spsession[self.spb['name']] = app_sess
        self.allspsessions.append(app_sess)

        self.step.genStep("Verify that RA process started and Appliance sending RA Message to Host.")
        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.spb['name'])
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to TGs %s." % self.tg_names[0])
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



