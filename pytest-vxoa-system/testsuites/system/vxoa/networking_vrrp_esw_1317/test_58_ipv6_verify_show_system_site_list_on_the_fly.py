import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1317,
    pytest.mark.networking_vrrp_esw_1317_ipv6,
    pytest.mark.test_58_ipv6_verify_show_system_site_list_on_the_fly
]
class test58Ipv6VerifyShowSystemSiteListOnTheFly(SystemVxoaVRRPTempESW1463, TestCase):
    """
    topology :


                                    +--------------+
                                    |   +------+   |
                                    |   | ECVA |   |
                                    |   +------+   |
                                    |      |       |        +------+
            TGA ----- VRRP-------- -|      | HA    |------- | ECVC |---------- TGC2
                                    |      |       |        +------+
                                    |  +------+    |
                                    |  | ECVB |    |
                                    |  +------+    |
                                    |              |
                                    +--------------+
    Testcase :
        1.Verify the vrrp peer status in log messages in remote side appliance
        2.Verify "show system site-list" on the fly
        3.Verify "show system site-list dump" on the fly

    Steps:--
        1. Configure IPv6 VRRP on LAN Interfaces
        2. Verify if router with higher priority is selected as Master and lower priority router becomes backup router in IPv6 VRRP
        3. Get the output of 'show system site-list dump' on appliances and verify the VRRP master status
        4. Get the output of 'show system site-list dump' on remote appliance and verify the VRRP master status
        5. Bring up the vrrp backup priority of ECVB & Verify the Site-list dump on switchover
        6. Verify the VRRP master status on remote appliance after switchover

    Jira Id : ESW-1317
    author: Pavan
    Category/group:VRRP
    Feature:VRRP
    Task: TE-1451
    Supported version: <redacted-ip>

    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.gmsrest = GmsRest()
        # Appliances Info
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # nePk
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.sp_nepk = [a_ne, b_ne]
        self.sps = GmsTestGlobals().getTestbed().SPs()
        # SP session
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        ''' 
        This will be used if we want to use REST API from an appliance or orchestrator, By default we will use 
        appliance REST API's
        '''
        self.vrrp_rest_type = 'gms'

        # TG connected in Vip side
        self.tb_name_prefix = ApMgmGlobals.getTestbed().testbed['name']
        self.tgs_name = [self.tb_name_prefix + '-TGA', self.tb_name_prefix + '-TGC2']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        self.master_prirority = self.drive_data['priority'][0]
        self.backup_prirority = self.drive_data['priority'][1]
        self.switch_over_prirority = self.drive_data['priority'][2]
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.ecva_expected_state = self.drive_data['vrrp_states'][0]
        self.ecva_expected_state_new = self.drive_data['vrrp_states'][1]
        self.ecvb_expected_state = self.drive_data['vrrp_states'][1]
        self.ecvb_expected_state_new = self.drive_data['vrrp_states'][0]

    def setUp(self):

        self.init()
        self.ipv4_pkt_loss_treshold = int(self.drive_data['traffic_treshold'][0])
        self.ipv6_pkt_loss_treshold = int(self.drive_data['traffic_treshold'][1])
        self.zero_pkt_loss_treshold = int(self.drive_data['traffic_treshold'][2])
        self.ecva_expected_state = self.drive_data['vrrp_states'][0]
        self.ecvb_expected_state = self.drive_data['vrrp_states'][1]
        self.ecva_lan0_temp_ip = self.drive_data['temp_link_local_ips'][0]
        self.ecvb_lan0_temp_ip = self.drive_data['temp_link_local_ips'][1]
        self.group = self.drive_data['group']
        self.temp_vlan_ip = self.drive_data['temp_vlan_ipv6_range'][0]
        self.temp_vlan_id = self.drive_data['temp_vlan_id']

        self.expected_flow_details = [
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Expedited movement to new vrrp primary node', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'}
        ]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def test_58_ipv6_verify_show_system_site_list_on_the_fly(self):

        self.step.genStep("Set log level to notice on remote appliance")
        self.spsessions[2].execute('logging local notice')
        self.spsessions[2].execute('logg feature convergence notice')

        self.step.genStep("Configure IPv6 VRRP on LAN Interfaces")
        self.vrrp_rest_type = 'gms'
        self.step.genInfo("Removing any existing  VRRP configuration on both appliances")
        for sp in range(2):
            res = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], [])
            self.step.genInfo(res)
        time.sleep(10)

        # Configure IPv6 VRRP on the first interface pair (using the first group ID)
        self.configVRRPByRest(sp=0, interface='lan0', adv_timer=10,group_id=self.group[1],
                                 vipaddr=self.tb_params['VRRP_AB-V6'],
                                 priority=int(self.master_prirority), tracker=True,ipv6=True)
        self.configVRRPByRest(sp=1, interface='lan0', adv_timer=10,group_id=self.group[1],
                                 vipaddr=self.tb_params['VRRP_AB-V6'],
                                 priority=int(self.backup_prirority), tracker=True,ipv6=True)


        # Verify the IPv6 VRRP configuration
        self.verifyVRRPConfigByRest(sp=0, vipaddr=self.tb_params['VRRP_AB-V6'] ,adv_timer=10,
                                   priority=int(self.master_prirority), tracker=True, ipv6=True)

        self.verifyVRRPConfigByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-V6'] ,adv_timer=10,
                                   priority=int(self.backup_prirority), tracker=True, ipv6=True)

        self.step.genInfo("Waiting for assigning master & backup in IPv6 VRRP")
        time.sleep(80)

        self.step.genStep("Verify if router with higher priority is selected as Master and lower priority router becomes backup router in IPv6 VRRP")
        ipv6_vrrp_data = self.getVRRPByRest(sp=0)
        if ipv6_vrrp_data and len(ipv6_vrrp_data) > 0:
            self.ecva_vrrp_state = ipv6_vrrp_data[0]['mode']
            assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                       'ECVA is not selected as Master even having more priority than ECVB in IPv6 VRRP')
        else:
            self.step.genWarning("No IPv6 VRRP data found for ECVA")

        ipv6_vrrp_data_b = self.getVRRPByRest(sp=1)
        if ipv6_vrrp_data_b and len(ipv6_vrrp_data_b) > 0:
            self.ecvb_vrrp_state = ipv6_vrrp_data_b[0]['mode']
            assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state,
                        'ECVB is not selected as Backup even having less priority than ECVA in IPv6 VRRP')
        else:
            self.step.genWarning("No IPv6 VRRP data found for ECVB")

        self.step.genStep("BEFORE : Get the output of 'show system site-list dump' on appliances")
        initial_dump = self.getHAShowSystemSiteListDump()

        self.step.genInfo("BEFORE : Check for Primary and Backup Device Details on site-list dump")
        for key, value in initial_dump.items():
            if 'ECVA' in key.upper():
                assert_true(
                    '50' in value['DEVICE STATUS'] and 'lan0' in value['Tracker instance ifname'] and self.group[1] in
                    value['Tracker instance vrrp group id'],
                    f"VRRP Master info Incorrect on ECVA {key, value} Expected Master:50 , Backup:60 , correct interface and vrrp group")
            if 'ECVB' in key.upper():
                assert_true(
                    '60' in value['DEVICE STATUS'] and 'lan0' in value['Tracker instance ifname'] and self.group[1] in
                    value['Tracker instance vrrp group id'],
                    f"VRRP Backup info Incorrect on ECVB {key, value} Expected Master:50 , Backup:60 , correct interface and vrrp group")

        self.step.genInfo("BEFORE : Get the output of 'show system site-list dump' on remote appliance")
        remote_dump = self.getRemoteShowSystemSiteListDump()

        self.step.genInfo("BEFORE : Check for Primary and Backup Device Details on remote appliance site-list dump")
        for key, value in remote_dump.items():
            if 'DEVICE' in value.keys():
                assert_true('40' in value['DEVICE STATUS'],
                            f"Remote Appliance  info Incorrect on ECVC {key, value} expected 40 for Remote appliance device status")
            if 'master' in value.keys():
                assert_true(value['master']['peerid'] == initial_dump[self.sps[0]['name']]['System ID'],
                            f"VRRP Master info Incorrect on remote appliance {key, value} expected {initial_dump[self.sps[0]['name']]['System ID']} for master peerid")
            if 'backup' in value.keys():
                assert_true(value['backup']['peerid'] == initial_dump[self.sps[1]['name']]['System ID'],
                            f"VRRP Backup info Incorrect on remote appliance {key, value} expected {initial_dump[self.sps[1]['name']]['System ID']} for backup peerid")


        remote_logs = self.getRemoteApplianceVRRPLogs()
        self.step.genInfo("BEFORE : VRRP related logs from remote appliance : %s" % remote_logs)
        a_list = []
        b_list = []
        for line in remote_logs.splitlines():
            if initial_dump[self.sps[0]['name']]['System ID'] in line and "state" in line and "tid" in line:
                a_list.append(line)
                #
                # assert_true("state 50" in line,
                #         f"state 50 not found for Master, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {line}")
            elif initial_dump[self.sps[1]['name']]['System ID'] in line and "state" in line and "tid" in line:
                b_list.append(line)
                # assert_true("state 60" in line,
                #         f"state 60 not found  for Backup, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {line}")
        self.step.genInfo("VRRP related logs from remote appliance for ECVA : \n\n %s" % a_list)
        self.step.genInfo("VRRP related logs from remote appliance for ECVB : \n\n %s" % b_list)

        assert_true("state 50" in a_list[-1],
                        f"state 50 not found for Master, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {a_list[-1]}")
        assert_true("state 60" in b_list[-1],
                    f"state 60 not found  for Backup, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {b_list[-1]}")

        self.step.genInfo("Bring up the vrrp backup priority of ECVB & Verify the Site-list dump on switchover")
        self.configVRRPByRest(sp=1, interface='lan0', adv_timer=10,group_id=self.group[1],
                                 vipaddr=self.tb_params['VRRP_AB-V6'],
                                 priority=int(self.switch_over_prirority), tracker=True,ipv6=True)
        time.sleep(10)

        switch_over_dump = self.getHAShowSystemSiteListDump()

        self.step.genInfo("AFTER : Check for Primary and Backup Device Details on site-list dump post switchover")
        for key, value in switch_over_dump.items():
            if 'ECVB' in key.upper():
                assert_true(
                    '50' in value['DEVICE STATUS'] and 'lan0' in value['Tracker instance ifname'] and self.group[1] in
                    value['Tracker instance vrrp group id'],
                    f"VRRP Master info Incorrect on ECVA {key, value} Expected Master:50 , Backup:60,  correct interface and vrrp group")
            if 'ECVA' in key.upper():
                assert_true(
                    '60' in value['DEVICE STATUS'] and 'lan0' in value['Tracker instance ifname'] and self.group[1] in
                    value['Tracker instance vrrp group id'],
                    f"VRRP Backup  info Incorrect on ECVB {key, value} Expected Master:50 , Backup:60,  correct interface and vrrp group")

        self.step.genInfo("AFTER : Get the output of 'show system site-list dump' on remote appliance after switchover")
        remote_dump_after = self.getRemoteShowSystemSiteListDump()

        self.step.genInfo("AFTER : Check for Primary and Backup Device Details on remote appliance site-list dump")
        for key, value in remote_dump_after.items():
            if 'DEVICE' in value.keys():
                assert_true('40' in value['DEVICE STATUS'],
                            f"Remote Appliance  info Incorrect on ECVC {key, value} expected 40 for Remote appliance device status")
            if 'master' in value.keys():
                assert_true(value['master']['peerid'] == initial_dump[self.sps[1]['name']]['System ID'],
                            f"VRRP Master info Incorrect on remote appliance {key, value} expected {initial_dump[self.sps[0]['name']]['System ID']} for master peerid")
            if 'backup' in value.keys():
                assert_true(value['backup']['peerid'] == initial_dump[self.sps[0]['name']]['System ID'],
                            f"VRRP Backup info Incorrect on remote appliance {key, value} expected {initial_dump[self.sps[1]['name']]['System ID']} for backup peerid")

        remote_logs_after = self.getRemoteApplianceVRRPLogs()
        self.step.genInfo("VRRP related logs from remote appliance : %s" % remote_logs_after)
        a_list.clear()
        b_list.clear()
        for line in remote_logs_after.splitlines():
            if initial_dump[self.sps[1]['name']]['System ID'] in line and "state" in line and "tid" in line:
                b_list.append(line)
                # assert_true("state 50" in line,
                #             f"state 50 not found for Master, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {line}")
            elif initial_dump[self.sps[0]['name']]['System ID'] in line and "state" in line and "tid" in line:
                a_list.append(line)
                # assert_true("state 60" in line,
                #             f"state 60 not found  for Backup, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {line}")
        self.step.genInfo("VRRP related logs from remote appliance for ECVA: \n\n %s" % a_list)
        self.step.genInfo("VRRP related logs from remote appliance for ECVB: \n\n %s" % b_list)

        assert_true("state 50" in b_list[-1],
                    f"state 50 not found for Master, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {b_list[-1]}")
        assert_true("state 60" in a_list[-1],
                    f"state 60 not found  for Backup, State incorrect after switchover, Expected Master:50 , Backup:60 in line \n {a_list[-1]}")


def tearDown(self):
        try:
            self.tgs[0]['tgsess'].execute("killall -9 iperf3")
            self.tgs[1]['tgsess'].execute("killall -9 iperf3")
            time.sleep(5)
            self.step.genInfo("Removing any existing  VRRP configuration on both appliances")
            for sp in range(2):
                res = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], [])
                self.step.genInfo(res)
            time.sleep(10)

            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
