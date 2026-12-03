import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_021_config_ra_prefix_from_cli
]
class Test021ConfigRaPrefixFromCli(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78641: Configuration of RA Prefix from appliance CLI.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Add prefix from CLI.
        3. Verify radvd conf file.
        4. Verify that RA process and Appliance sending RA Message to Host.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_021_config_ra_prefix_from_cli(self):
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

        self.ra_conf['prefix_id']['2'] = {"self": 2,
                                          "autonomous": True,
                                          "onlink": False,
                                          "prefix": (lab_credentials.get('ip6_0712') + "/64"),
                                          "prefixvalidlifetime": 100000,
                                          "prfrdlifetime": 100000}
        self.step.genStep("Add prefix %s form CLI." % self.ra_conf['prefix_id']['2']['prefix'])
        prefix_id = self.ra_conf['prefix_id']['2']['self']
        prefix = self.ra_conf['prefix_id']['2']['prefix']
        valid_lifetime = self.ra_conf['prefix_id']['2']['prefixvalidlifetime']
        prfrd_lifetime = self.ra_conf['prefix_id']['2']['prfrdlifetime']
        cmds = ['rtadv %s prefix-id %s' % (self.ra_intf1, prefix_id),
                'rtadv %s prefix-id %s prefix %s' % (self.ra_intf1, prefix_id, prefix),
                'rtadv %s prefix-id %s set-autonomous-flag' % (self.ra_intf1, prefix_id),
                'no rtadv %s prefix-id %s set-onlink-flag' % (self.ra_intf1, prefix_id),
                'rtadv %s prefix-id %s preferred-lifetime %s' % (self.ra_intf1, prefix_id, prfrd_lifetime),
                'rtadv %s prefix-id %s valid-lifetime %s' % (self.ra_intf1, prefix_id, valid_lifetime)]
        self.spb_sess.execute('conf t')
        for cmd in cmds:
            self.spb_sess.execute(cmd)

        self.spb_sess.execute('write memory')
        self.spb_sess.execute('exit')

        self.step.genStep('Verify radvd conf file, radvd service and RA messages to host after adding prefix from CLI.')
        self.patterns = self.parse_exp_tcpdump_pattern_from_ra_config(self.ra_conf)
        self.exp_prefixes = [x['prefix'] for x in self.ra_conf['prefix_id'].values()]

        assert_true(self.is_radvd_service_running(self.spsession[self.sps[0]['name']]),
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



