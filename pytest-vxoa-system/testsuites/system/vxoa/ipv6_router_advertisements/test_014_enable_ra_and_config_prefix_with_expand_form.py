import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_014_enable_ra_and_config_prefix_with_expand_form
]
class Test014EnableRaAndConfigPrefixWithExpandForm(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78634: Configure the lan interface to be an advertising interface with prefix expand form <redacted-ip>/64.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Configure RA on lan0 with use "<redacted-ip>/64" as prefix in RA config.
        2. Verify the radvd Configuration file has the prefix added.
        3. Verify that RA process started and Appliance sending RA Message to Host.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.ra_conf['prefix_id']['1']['prefix'] = (lab_credentials.get('ip6_0823') + "/64")

    def test_014_enable_ra_and_config_prefix_with_expand_form(self):
        self.config_ra(self.spb, self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                       reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.spb['name'])

        # Using expanded form "<redacted-ip>/64" as prefix while configuring RA on lan0 using REST API post request,
        # RA should be enabled successfully.
        # After REST API post request, expanded form "<redacted-ip>/64" is getting saved as compressed form "<redacted-ip>/64"
        # So using "<redacted-ip>/64" while configuring RA and using "<redacted-ip>/64" while verifying the radvd configuration file and RA messages.
        self.ra_conf['prefix_id']['1']['prefix'] = (lab_credentials.get('ip6_0824') + "/64")
        self.patterns = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf)
        self.exp_prefixes = [x['prefix'] for x in self.ra_conf['prefix_id'].values()]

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



