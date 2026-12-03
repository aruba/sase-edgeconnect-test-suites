import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_018_ra_config_prefix_options_valid_lifetime_preferred_lifetime_infinity
]
class Test018RaConfigPrefixOptionsValidLifetimePreferredLifetimeInfinity(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78638: RA Configuration Setting tab Prefix Options Valid lifetime and Preferred Lifetime infinity.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Configure RA on lan0 by adding infinity lifetime (4294967295) for Valid lifetime and Preferred Lifetime in RA config.
        2. Verify the radvd Configuration.
        3. Verify that RA process started and Appliance sending RA Message to Host.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.ra_conf['prefix_id']['1']['prefixvalidlifetime'] = self.prefix_lifetime_infinity
        self.ra_conf['prefix_id']['1']['prfrdlifetime'] = self.prefix_lifetime_infinity

    def test_018_ra_config_prefix_options_valid_lifetime_preferred_lifetime_infinity(self):
        self.config_ra(self.spb, self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                       reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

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



