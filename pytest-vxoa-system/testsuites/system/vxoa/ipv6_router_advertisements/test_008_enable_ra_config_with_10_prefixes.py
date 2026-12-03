import pytest
import random
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_008_enable_ra_config_with_10_prefixes
]
class Test008EnableRaConfigWith10Prefixes(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78628: Configure RA on IPv6 Interface with appropriate 10 prefixes.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Add 10 prefixes to the RA configuration.
        3. Verify the radvd Configuration file has all the prefixes added.
        4. Verify that RA process started and Appliance sending RA Message to Host.
        5. Verify all the prefixes are advertised in the RA message.
    """

    def init(self):
        self.prefix_valid_lifetime_range = self.drive_data['prefix_valid_lifetime_range'][0].split('-')
        self.prefix_prfrd_lifetime_range = self.drive_data['prefix_prfrd_lifetime_range'][0].split('-')
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        for i in range(2, 11):
            prefix_prfrd_lifetime = random.randint(
                int(self.prefix_prfrd_lifetime_range[0]),
                int(self.prefix_prfrd_lifetime_range[1])
            )

            #prefix valid lifetime must be greater than preferred lifetime
            prefix_valid_lifetime = random.randint(
                prefix_prfrd_lifetime + 1,
                int(self.prefix_valid_lifetime_range[1])
            )
            self.ra_conf['prefix_id'][str(i)] =  {"self": i,
                                                  "autonomous": random.choice([True, False]),
                                                  "onlink": random.choice([True, False]),
                                                  "prefix": "%s::/64" % (3001 + i*500),
                                                  "prefixvalidlifetime": prefix_valid_lifetime,
                                                  "prfrdlifetime": prefix_prfrd_lifetime}

    def test_008_enable_ra_config_with_10_prefixes(self):
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])
        self.extra_config()
        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.sps[0]['name'])
        self.verify_cli_sh_rtadv(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        self.step.genStep("Verify appliance sending RA Message to Host")
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



