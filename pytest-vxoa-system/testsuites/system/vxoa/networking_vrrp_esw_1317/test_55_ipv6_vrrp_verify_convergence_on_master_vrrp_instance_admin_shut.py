import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1317,
    pytest.mark.networking_vrrp_esw_1317_ipv6,
    pytest.mark.test_55_ipv6_vrrp_verify_convergence_on_master_vrrp_instance_admin_shut
]
class test55Ipv6VrrpVerifyConvergenceOnMasterVrrpInstanceAdminShut(SystemVxoaVRRPTempESW1463, TestCase):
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
    Testcase : Operational shut the master appliance and verify the packet loss and convergence time on switchover

    Steps:--
        1. Configure IPv6 VRRP on LAN Interfaces
        2. Verify if router with higher priority is selected as Master and lower priority router becomes backup router in IPv6 VRRP
        3. Send traffic from TGC2 to TGA and verify the traffic is passing through ECVA
        4. admin shut Master Appliance Ecva vrrp instance
        5. Verify the traffic flow after convergence to ensure expedited movement is set to Yes
        6. Verify packet loss is within acceptable limits after convergence
        7. Abort the traffic and get the iperf stats
        8. Verify if router with higher priority is selected as Master and lower priority router becomes backup router
        9. restore vrrp instance on Master Appliance Ecva
        10. Verify if router with higher priority is selected as Master and lower priority router becomes backup router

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


        self.expected_flow_details = [
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Expedited movement to new vrrp primary node',
             'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'}
        ]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

        self.temp_vlan_ip = self.drive_data['temp_vlan_ipv6_range'][0]
        self.temp_vlan_id = self.drive_data['temp_vlan_id']

    def test_55_ipv6_vrrp_verify_convergence_on_master_vrrp_instance_admin_shut(self):

        self.step.genStep("Configure IPv6 VRRP on LAN Interfaces")
        self.vrrp_rest_type = 'gms'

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
        time.sleep(70)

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


        self.step.genInfo("Send traffic from TGC2 to TGA and verify the traffic is passing through ECVA")
        self.send_iperf_traffic_vrrp_convergence(self.tgs[0]['tgsess'],self.tgs[1]['tgsess'],server_ip=self.tb_params['TGA-ETH1-V6'])
        time.sleep(15)

        self.step.genStep("admin shut Master Appliance Ecva vrrp instance")
        # self.spsessions[0].execute('interface lan0 vrrp 10 admin down'

        self.configVRRPByRest(sp=0, interface='lan0', adv_timer=10,group_id=self.group[1],
                                 vipaddr=self.tb_params['VRRP_AB-V6'],enable='Down',
                                 priority=int(self.master_prirority), tracker=True,ipv6=True)
        time.sleep(5)
        assert_true(self.getVRRPByRest(sp=0)[0]['enable'] == 'Down', 'VRRP instance is not in admin down state on Master Appliance Ecva')
        assert_true(self.getVRRPByRest(sp=0)[0]['mode'] == 'init', 'VRRP instance mode is not in init state on Master Appliance Ecva')



        time.sleep(40)
        self.step.genInfo("Verify the traffic flow after convergence to ensure expedited movement is set to Yes")
        self.verify_flows(sp=self.sps[2], src_ip=self.tb_params['TGC2-ETH1-V6'],
                              dst_ip=self.tb_params['TGA-ETH1-V6'],ports=['5201'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo("Abort the traffic and get the iperf stats")
        self.iperf_traffic_stats = self.getIperfTrafficOutput(self.tgs[0]['tgsess'],self.tgs[1]['tgsess'])
        self.step.genInfo("ipv6 Traffic stats: %s" % self.iperf_traffic_stats)

        self.step.genStep(
            "Verify if router with higher priority is selected as Master and lower priority router becomes backup router")
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state_new,
                    'ECVB is not selected as Master even after Master went for graceful reboot')

        self.step.genInfo("Verify packet loss is within acceptable limits after convergence")
        assert_true(self.iperf_traffic_stats is not None, "No iperf stats found")
        assert_true(int(self.iperf_traffic_stats['server']['lost']) <= self.ipv6_pkt_loss_treshold,
                    f"Packet loss is more than expected. Loss: {self.iperf_traffic_stats['server']['lost']} Expected loss: <= {self.ipv6_pkt_loss_treshold}")
        assert_true(int(self.iperf_traffic_stats['client']['lost']) <= self.ipv6_pkt_loss_treshold,
                    f"Packet loss is more than expected. Loss: {self.iperf_traffic_stats['client']['lost']} Expected loss: <= {self.ipv6_pkt_loss_treshold}")
        assert_equal(int(self.iperf_traffic_stats['server']['lost']) , int(self.iperf_traffic_stats['client']['lost']),
                     f"Packet loss is not equal on both ends. Server Loss: {self.iperf_traffic_stats['server']['lost']}"
                     f", Client Loss: {self.iperf_traffic_stats['client']['lost']}")

        self.step.genInfo("restore vrrp instance on interface lan0 on Master Appliance Ecva")
        self.configVRRPByRest(sp=0, interface='lan0', adv_timer=10,group_id=self.group[1],
                                 vipaddr=self.tb_params['VRRP_AB-V6'],
                                 priority=int(self.master_prirority), tracker=True,ipv6=True)
        time.sleep(int(self.getVRRPByRest(sp=0)[0]['holddown'])+5)


        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genInfo("Waiting for assigning master & backup after reboot")
        self.step.genStep(
            "Verify if router with higher priority is selected as Master and lower priority router becomes backup router")
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]['mode']
        assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                    'ECVA is not selected as Master even having more priority than ECVB post graceful reboot')
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state,
                    'ECVB is not selected as Backup even having less priority than ECVA after graceful reboot')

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
