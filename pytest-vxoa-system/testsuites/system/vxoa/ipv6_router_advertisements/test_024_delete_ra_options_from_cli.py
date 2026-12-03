import pytest
import random

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_024_delete_ra_options_from_cli
]
class Test024DeleteRaOptionsFromCli(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78644: Delete RA Options form the appliance CLI and Verify radvd config file and RA process.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Delete RA Options from CLI.
        3. Verify that RA process started and Appliance sending RA Message to Host.
        4. Verify radvd conf file.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_024_delete_ra_options_from_cli(self):
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])
        
        self.step.genStep("Delete RA options form CLI.")
        # Updating RA options with expected values to verify the deletion of RA options.
        self.ra_conf['managedflag'] = False
        self.ra_conf['otherconfigflag'] = False
        self.ra_conf['linkmtu'] = 0
        # not changing the min & max interval values to reduce the test execution time.
        # self.ra_conf['maxinterval'] = 600
        # self.ra_conf['mininterval'] = 200
        self.ra_conf['hoplimit'] = 255
        self.ra_conf['routerpreference'] = 'medium'
        self.ra_conf['routerdeflifetime'] = 1800
        self.ra_conf['reachabletime'] = 0
        self.ra_conf['retranstimer'] = 0

        cmds = ['no rtadv %s set-managed-flag' % self.ra_intf1,
                'no rtadv %s set-other-config-flag' % self.ra_intf1,
                'no rtadv %s link-mtu' % self.ra_intf1,
                # 'no rtadv %s max-interval' % self.ra_intf1,
                # 'no rtadv %s min-interval' % self.ra_intf1,
                'no rtadv %s cur-hop-limit' % self.ra_intf1,
                'no rtadv %s default-preference' % self.ra_intf1,
                'no rtadv %s default-lifetime' % self.ra_intf1,
                'no rtadv %s reachable-time' % self.ra_intf1,
                'no rtadv %s retrans-timer' % self.ra_intf1]

        self.spb_sess.execute('conf t')
        for cmd in cmds:
            self.spb_sess.execute(cmd)

        self.spb_sess.execute('write memory')
        self.spb_sess.execute('exit')

        self.step.genStep('Verify radvd conf file, radvd service and RA messages to host after changing prefix options'
                          ' from CLI.')
        self.patterns = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf)
        self.exp_prefixes = [x['prefix'] for x in self.ra_conf['prefix_id'].values()]

        assert_true(self.is_radvd_service_running(self.spb_sess),
                    'radvd service is not running on %s.' % self.sps[0]['name'])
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
