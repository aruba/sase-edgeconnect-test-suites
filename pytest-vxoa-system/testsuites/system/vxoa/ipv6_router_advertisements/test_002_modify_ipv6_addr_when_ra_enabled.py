import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_002_modify_ipv6_addr_when_ra_enabled
]
class Test002ModifyIPv6AddrWhenRaEnabled(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78622: Modify the Ipv6 ip address when RA is enabled.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Verify that RA process started.
        3. Modify the RA enabled interface IP address.
        4. Verify that RA process is running and the process id should change (restarted/killed).
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_002_modify_ipv6_addr_when_ra_enabled(self):
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])
        assert_true(self.is_radvd_service_running(self.spsession[self.spb['name']]),
                    'radvd service is not running on %s.' % self.spb['name'])
        org_radvd_process_ids = self.get_radvd_process_ids(self.spb_sess)
        self.step.genStep("Modify the RA enabled interface IP address")
        self.spb_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.spb)
        old_ip = self.ipv6_addr[0].split("/")[0]
        new_ip = old_ip.split("::")[0] + "::" + str(int(old_ip.split("::")[1]) + 10)
        for mode_if in self.spb_deployment.get("modeIfs", []):
            if mode_if.get("ifName") == self.ra_intf1:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    if appliance_ip.get("ip") == old_ip:
                        appliance_ip["ip"] = new_ip
                        break
        self.step.genInfo("Deployment data is: %s" % self.spb_deployment)
        appliancePostBySp(RestURL.DEPLOYMENT, self.spb_deployment, self.spb)
        time.sleep(30)
        assert_true(self.is_radvd_service_running(self.spsession[self.spb['name']]),
                    'radvd service is not running on %s.' % self.spb['name'])
        new_radvd_process_ids = self.get_radvd_process_ids(self.spb_sess)
        self.step.genInfo("Initial radvd process ids: %s, radvd process ids after IP change: %s." %
                          (org_radvd_process_ids, new_radvd_process_ids))
        assert_not_equal(org_radvd_process_ids, new_radvd_process_ids,
                     'radvd process id is not changed after modifying the ipv6 address.')
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to Host")
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



