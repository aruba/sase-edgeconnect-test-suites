import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_004_config_ra_on_two_lan_intfs
]
class Test004ConfigRaOnTwoLanIntfs(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78624: Configure RA on two lan interfaces.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured two lan interfaces (lan0, lan1).
        2. Verify that RA process running on both the interfaces.
        3. Verify the Radvd Configuration file has each interface respective configuration details.
        4. Verify the Appliance is sending RA Messages to two hosts.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.ra_conf1 = self.ra_conf
        self.ra_conf2 = copy.deepcopy(self.ra_conf)
        self.ra_conf2['self'] = self.ra_intf2
        self.exp_prefixes2 = [x['prefix'] for x in self.ra_conf2['prefix_id'].values()]
        self.patterns2 = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf2)

    def test_004_config_ra_on_two_lan_intfs(self):
        self.patterns1 = self.patterns
        self.exp_prefixes1 = self.exp_prefixes
        self.config_ra(self.spb, self.ra_intf1, managed_flag=self.ra_conf1['managedflag'],
                       other_flag=self.ra_conf1['otherconfigflag'], link_mtu=self.ra_conf1['linkmtu'],
                       max_interval=self.ra_conf1['maxinterval'], min_interval=self.ra_conf1['mininterval'],
                       hop_limit=self.ra_conf1['hoplimit'], rtr_pref=self.ra_conf1['routerpreference'],
                       rtr_def_lifetime=self.ra_conf1['routerdeflifetime'],
                       reachable_time=self.ra_conf1['reachabletime'],
                       retrans_timer=self.ra_conf1['retranstimer'], prefix_options=self.ra_conf1['prefix_id'])

        self.config_ra(self.spb, self.ra_intf2, managed_flag=self.ra_conf2['managedflag'],
                       other_flag=self.ra_conf2['otherconfigflag'], link_mtu=self.ra_conf2['linkmtu'],
                       max_interval=self.ra_conf2['maxinterval'], min_interval=self.ra_conf2['mininterval'],
                       hop_limit=self.ra_conf2['hoplimit'], rtr_pref=self.ra_conf2['routerpreference'],
                       rtr_def_lifetime=self.ra_conf2['routerdeflifetime'],
                       reachable_time=self.ra_conf2['reachabletime'],
                       retrans_timer=self.ra_conf2['retranstimer'], prefix_options=self.ra_conf2['prefix_id'])

        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.spb['name'])
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf1, self.ra_conf1)
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf2, self.ra_conf2)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf1)
        self.verify_radvd_file(self.spb_sess, self.ra_intf2, self.ra_conf2)
        self.step.genStep("Verify appliance sending RA Message to TGs %s." % str(self.tg_names))
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns1)
        self.verify_pattern_on_tg_tcpdump(self.tgs[1], self.patterns2)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes1)
        #self.verify_tg_ipv6_prefix(self.tgs[1], self.exp_prefixes2)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes1)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[2], self.exp_prefixes2)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



