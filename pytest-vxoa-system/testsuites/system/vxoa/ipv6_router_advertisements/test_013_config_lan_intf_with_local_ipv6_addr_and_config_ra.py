import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_013_config_lan_intf_with_local_ipv6_addr_and_config_ra
]
class Test013ConfigLanIntfWithLocalIpv6AddrAndConfigRa(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78633: Configure lan interface with IPv6 local address and config RA on it.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. On deployment page configure ipv6 local address on lan0.
        2. Configure RA on lan0 with use "<redacted-ip>/64" as prefix in RA config.
        3. Verify that RA process started and Appliance sending RA Message to Host.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.ipv6_local_addr = (lab_credentials.get('ip6_0954'))
        self.ipv6_local_prefix = (lab_credentials.get('ip6_0952') + "/64")
        self.ra_conf['prefix_id']['1']['prefix'] = self.ipv6_local_prefix

    def test_013_config_lan_intf_with_local_ipv6_addr_and_config_ra(self):
        dep_data = copy.deepcopy(self.spb_init_org_deployment)
        for mode_if in dep_data.get("modeIfs", []):
            if mode_if.get("ifName") == self.ra_intf1:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    if appliance_ip["ip"] == self.drive_data['ipv6_addr'][0].split('/')[0]:
                        appliance_ip["ip"] = self.ipv6_local_addr
                        appliance_ip["mask"] = '64'
                        appliance_ip["wanNexthop"] = ('::')
                        break
        self.step.genStep("Update %s interface ip with local ipv6 address %s." % (self.ra_intf1, self.ipv6_local_addr))
        self.step.genInfo("Deployment data is: %s" % dep_data)
        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, self.spb)

        self.config_ra(self.spb, self.ra_intf1, ip=self.ipv6_local_addr, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                       reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.spb['name'])

        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to TGs %s." % self.tg_names[0])
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)


    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



