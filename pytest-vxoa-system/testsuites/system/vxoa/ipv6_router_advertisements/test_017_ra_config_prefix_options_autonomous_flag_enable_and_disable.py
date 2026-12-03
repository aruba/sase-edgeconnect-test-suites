import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_017_ra_config_prefix_options_autonomous_flag_enable_and_disable
]
class Test017RaConfigPrefixOptionsAutonomousFlagEnableAndDisable(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78637: RA Configuration Setting tab Prefix Options Autonomous flag enable/disable.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Configure RA on lan0 by adding 2 prefixes one with autonomous flag enable & other one with disable in RA config.
        2. Verify the radvd Configuration.
        3. Verify that RA process started.
        4. Disable prefix should not send it prefix address to the Host
        5. Enable Prefix should send it prefix address to the host
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.ra_conf['prefix_id']['2'] = {"self": 2,
                                          "autonomous": False,
                                          "onlink": True,
                                          "prefix": (lab_credentials.get('ip6_0712') + "/64"),
                                          "prefixvalidlifetime": 86400,
                                          "prfrdlifetime": 14400}

    def test_017_ra_config_prefix_options_autonomous_flag_enable_and_disable(self):
        self.config_ra(self.spb, self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                       reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])
        time.sleep(30)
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



