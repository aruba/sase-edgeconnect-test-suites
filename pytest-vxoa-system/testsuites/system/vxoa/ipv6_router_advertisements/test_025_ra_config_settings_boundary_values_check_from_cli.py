import pytest
import random

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_025_ra_config_settings_boundary_values_check_from_cli
]
class Test025RaConfigSettingsBoundaryValuesCheckFromCli(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78645: RA Configuration Setting Tab Boundary Values.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Set minimum values for RA options from CLI.
        3. Verify that RA process started and Appliance sending RA Message to Host.
        4. Verify radvd conf file.
        5. Set maximum values for RA options from CLI.
        6. Verify that RA process started and Appliance sending RA Message to Host.
        7. Verify radvd conf file.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_025_ra_config_settings_boundary_values_check_from_cli(self):
        self.config_ra(self.sps[0], self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                       other_flag=self.ra_conf['otherconfigflag'], link_mtu=self.ra_conf['linkmtu'],
                       max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                       hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                       rtr_def_lifetime=self.ra_conf['routerdeflifetime'], reachable_time=self.ra_conf['reachabletime'],
                       retrans_timer=self.ra_conf['retranstimer'], prefix_options=self.ra_conf['prefix_id'])

        self.step.genStep("Set minimum values for all RA options form CLI.")
        self.ra_conf['linkmtu'] = int(self.drive_data['link_mtu_range'][0].split('-')[0])
        self.ra_conf['maxinterval'] = int(self.drive_data['max_interval_range'][0].split('-')[0])
        self.ra_conf['mininterval'] = int(self.drive_data['min_interval_range'][0].split('-')[0])
        self.ra_conf['hoplimit'] = int(self.drive_data['cur_hop_limit_range'][0].split('-')[0])
        self.ra_conf['routerdeflifetime'] = int(self.drive_data['def_route_lifetime_range'][0].split('-')[0])
        self.ra_conf['reachabletime'] = int(self.drive_data['reachable_time_range'][0].split('-')[0])
        self.ra_conf['retranstimer'] = int(self.drive_data['retrans_timer_range'][0].split('-')[0])
        self.ra_conf['prefix_id']['1']['prefixvalidlifetime'] = int(
            self.drive_data['prefix_valid_lifetime_range'][0].split('-')[0])
        self.ra_conf['prefix_id']['1']['prfrdlifetime'] = int(
            self.drive_data['prefix_prfrd_lifetime_range'][0].split('-')[0])

        cmds = ['rtadv %s link-mtu %s' % (self.ra_intf1, self.ra_conf['linkmtu']),
                'rtadv %s max-interval %s' % (self.ra_intf1, self.ra_conf['maxinterval']),
                'rtadv %s min-interval %s' % (self.ra_intf1, self.ra_conf['mininterval']),
                'rtadv %s cur-hop-limit %s' % (self.ra_intf1, self.ra_conf['hoplimit']),
                'rtadv %s default-preference %s' % (self.ra_intf1, self.ra_conf['routerpreference']),
                'rtadv %s default-lifetime %s' % (self.ra_intf1, self.ra_conf['routerdeflifetime']),
                'rtadv %s reachable-time %s' % (self.ra_intf1, self.ra_conf['reachabletime']),
                'rtadv %s retrans-timer %s' % (self.ra_intf1, self.ra_conf['retranstimer']),
                'rtadv %s prefix-id 1 preferred-lifetime %s' % (self.ra_intf1,
                                                                self.ra_conf['prefix_id']['1']['prefixvalidlifetime']),
                'rtadv %s prefix-id 1 valid-lifetime %s' % (self.ra_intf1,
                                                            self.ra_conf['prefix_id']['1']['prfrdlifetime'])]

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
        self.verify_radvd_file(self.spb_sess, self.ra_intf1, self.ra_conf)
        #self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)
        self.step.genStep("Verify appliance sending RA Message to Host")
        self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)

        self.step.genStep("Set maximum values for all RA options form CLI.")
        self.ra_conf['linkmtu'] = int(self.drive_data['link_mtu_range'][0].split('-')[1])
        self.ra_conf['maxinterval'] = int(self.drive_data['max_interval_range'][0].split('-')[1])
        self.ra_conf['mininterval'] = int(self.drive_data['min_interval_range'][0].split('-')[1])
        self.ra_conf['hoplimit'] = int(self.drive_data['cur_hop_limit_range'][0].split('-')[1])
        self.ra_conf['routerdeflifetime'] = int(self.drive_data['def_route_lifetime_range'][0].split('-')[1])
        self.ra_conf['reachabletime'] = int(self.drive_data['reachable_time_range'][0].split('-')[1])
        self.ra_conf['retranstimer'] = int(self.drive_data['retrans_timer_range'][0].split('-')[1])
        self.ra_conf['prefix_id']['1']['prefixvalidlifetime'] = int(
            self.drive_data['prefix_valid_lifetime_range'][0].split('-')[1])
        self.ra_conf['prefix_id']['1']['prfrdlifetime'] = int(
            self.drive_data['prefix_prfrd_lifetime_range'][0].split('-')[1])

        cmds = ['rtadv %s link-mtu %s' % (self.ra_intf1, self.ra_conf['linkmtu']),
                'rtadv %s max-interval %s' % (self.ra_intf1, self.ra_conf['maxinterval']),
                'rtadv %s min-interval %s' % (self.ra_intf1, self.ra_conf['mininterval']),
                'rtadv %s cur-hop-limit %s' % (self.ra_intf1, self.ra_conf['hoplimit']),
                'rtadv %s default-preference %s' % (self.ra_intf1, self.ra_conf['routerpreference']),
                'rtadv %s default-lifetime %s' % (self.ra_intf1, self.ra_conf['routerdeflifetime']),
                'rtadv %s reachable-time %s' % (self.ra_intf1, self.ra_conf['reachabletime']),
                'rtadv %s retrans-timer %s' % (self.ra_intf1, self.ra_conf['retranstimer']),
                'rtadv %s prefix-id 1 preferred-lifetime %s' % (
                self.ra_intf1, self.ra_conf['prefix_id']['1']['prefixvalidlifetime']),
                'rtadv %s prefix-id 1 valid-lifetime %s' % (
                self.ra_intf1, self.ra_conf['prefix_id']['1']['prfrdlifetime'])]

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
        # Removing tcpdump verification as it takes more than 22 minutes as we configure min interval value to 1350
        # self.step.genStep("Verify appliance sending RA Message to Host")
        # self.verify_pattern_on_tg_tcpdump(self.tgs[0], self.patterns)
        # self.verify_tg_ipv6_prefix(self.tgs[0], self.exp_prefixes)

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
