import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_esw_1317,
    pytest.mark.networking_vrrp_esw_1317_ipv4,
    pytest.mark.test_02_vrrp_apply_tracker_via_gms_and_verify_convergence_on_switchover
]
class test02VrrpApplyTrackerViaGmsAndVerifyConvergenceOnSwitchover(SystemVxoaVRRPTempESW1463, TestCase):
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
    Testcases :
        1.Apply tracker on VRRP instance though GMS and verify convergence on switchover
        2.Verify the packet loss during switchover in flows details of remote appliance and VRRP convergence time
        3.Verify that flows go through master on sending icmp or tcp or udp traffic from tg connected to remote to the common tg connected master & backup appliance
        4.Verify the flag "Expedited movement to new vrrp primary node" on flows page of remote appliance


    Steps:--
        1. Apply tracker to vrrp group via GMS on ECVA and ECVB
        2. Send traffic from TGC2 to TGA and verify the traffic is passing
        3. Increase vrrp backup priority of ECVB & Verify the traffic switchover
        4. Verify the traffic flow after convergence to ensure expedited movement is set to Yes
        5. Verify packet loss is within acceptable limits after convergence
        6. Abort the traffic and get the ping stats

    Jira Id : ESW-1317
    author: Pavan
    Category/group:VRRP
    Feature:VRRP
    Task: TE-1451
    Supported version: <redacted-ip>

    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.gmsrest = GmsRest()
        # Appliances Info
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # nePk
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.sp_nepk = [a_ne, b_ne]
        self.sps =GmsTestGlobals().getTestbed().SPs()
        # SP session
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        ''' 
        This will be used if we want to use REST API from an appliance or orchestrator, By default we will use 
        appliance REST API's
        '''
        self.vrrp_rest_type = 'gms'

        # TG connected in Vip side
        self.tb_name_prefix = ApMgmGlobals.getTestbed().testbed['name']
        self.tgs_name = [self.tb_name_prefix+'-TGA', self.tb_name_prefix+'-TGC2']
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Expedited movement to new vrrp primary node', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'}
        ]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))


    def test_02_vrrp_apply_tracker_via_gms_and_verify_convergence_on_switchover(self):

        self.configVRRPByRest(sp=0,vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.master_prirority),tracker=True)
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.backup_prirority),tracker=True)
        self.verifyVRRPConfigByRest(sp=0,vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.master_prirority),tracker=True)
        self.verifyVRRPConfigByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.backup_prirority),tracker=True)
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(75)
        self.step.genStep(
            "Verify if router with higher priority is selected as Master and lower priority router becomes backup router")
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]['mode']
        assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                    'ECVA is not selected as Master even having more priority than ECVB')
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state,
                    'ECVB is not selected as Backup even having less priority than ECVA')


        self.step.genInfo("Send traffic from TGC2 to TGA and verify the traffic is passing through ECVA")
        self.send_traffic_vrrp_convergence(src_sess=self.tgs[1]['tgsess'], dst_ip=self.tb_params['TGA-ETH1'])
        time.sleep(15)

        self.step.genInfo("Bring up the vrrp backup priority of ECVB & Verify the traffic switchover")
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.switch_over_prirority),tracker=True)
        time.sleep(10)
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state_new,
                    'ECVB is not selected as Backup even having less priority than ECVA')
        time.sleep(25)
        self.step.genInfo("Abort the traffic and get the ping stats")
        self.abortTraffic_vrrp_convergence(src_sess=self.tgs[1]['tgsess'])

        self.step.genInfo("Verify the traffic flow after convergence to ensure expedited movement is set to Yes")
        self.verify_flows(sp=self.sps[2], src_ip=self.tb_params['TGC2-ETH1'],
                              dst_ip=self.tb_params['TGA-ETH1'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo("Verify packet loss is within acceptable limits after convergence")
        ping_pkts_count = self.getPingStats_vrrp_convergence(src_sess=self.tgs[1]['tgsess'])
        self.step.genInfo(ping_pkts_count)
        pattern = r"(\d+)\s+packets transmitted,\s+(\d+)\s+received,\s+([\d\.]+)% packet loss"
        # text = "--- <redacted-ip> ping statistics ---\n338 packets transmitted, 338 received, 0% packet loss, time 337505ms"

        match = re.search(pattern, ping_pkts_count)
        if match:
            transmitted = int(match.group(1))
            received = int(match.group(2))
            packet_loss = float(match.group(3))
            pkt_loss_count = transmitted - received
            self.step.genInfo(f"Packets transmitted: {transmitted}")
            self.step.genInfo(f"Packets received: {received}")
            self.step.genInfo(f"Packet loss: {packet_loss}%")
            self.step.genInfo(f"Packet loss count: {pkt_loss_count}")

        assert (transmitted - received) <= self.ipv4_pkt_loss_treshold, \
                (f"Packet loss is more than expected. Transmitted: {transmitted}, Received: {received}, "
                 f"Loss: {packet_loss}% Lost pkts:{transmitted - received} expected loss: <= {self.ipv4_pkt_loss_treshold}")

    def tearDown(self):
        try:
            self.step.genInfo("Removing any existing  VRRP configuration on both appliances")
            for sp in range(2):
                res = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], [])
                self.step.genInfo(res)
            time.sleep(10)
            self.abortTraffic_teardown(src_sess=self.tgs[1]['tgsess'])
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)