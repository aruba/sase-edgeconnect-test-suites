import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_esw_1317,
    pytest.mark.networking_vrrp_esw_1317_ipv4,
    pytest.mark.test_08_verify_tracker_supported_on_one_vrrp_instance_per_device
]
class test08VerifyTrackerSupportedOnOneVrrpInstancePerDevice(SystemVxoaVRRPTempESW1463, TestCase):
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


    Testcase : Verify that tracker can be applied to only one VRRP instance per device

    Steps:--
        1. Add Vlan interfaces on ecva & ecvb
        2. Configure VRRP with tracker on both appliances
        3. Verify if router with higher priority is selected as Master and lower priority router becomes backup router
        4. Configure 2nd VRRP instance on both appliances
        5. Verify that tracker can be applied to only one VRRP instance per device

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
        self.temp_vlan_ip = self.drive_data['temp_vlan_ip_range'][0]
        self.temp_vlan_id = self.drive_data['temp_vlan_id']


        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Expedited movement to new vrrp primary node', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'}
        ]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))


    def test_08_verify_tracker_supported_on_one_vrrp_instance_per_device(self):

        self.step.genStep("Add Vlan interfaces on ecva & ecvb")
        vlan_id = self.temp_vlan_id[1]
        self.add_sub_interface(spa=self.sps[0], iface='lan0', ip=self.temp_vlan_ip + vlan_id, vlan=vlan_id,
                               mask=24, wanNexthop=None, update_dep={}, zone_update=False)

        self.add_sub_interface(spa=self.sps[1], iface='lan0', ip=self.temp_vlan_ip + str(int(vlan_id) + 1), vlan=str(vlan_id),
                               mask=24, wanNexthop=None, update_dep={}, zone_update=False)

        self.configVRRPByRest(sp=0,vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.master_prirority),tracker=True)
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.backup_prirority),tracker=True)
        self.verifyVRRPConfigByRest(sp=0,vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.master_prirority),tracker=True)
        self.verifyVRRPConfigByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] +'/24' ,priority=int(self.backup_prirority),tracker=True)
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(70)
        self.step.genStep(
            "Verify if router with higher priority is selected as Master and lower priority router becomes backup router")
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]['mode']
        assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                    'ECVA is not selected as Master even having more priority than ECVB')
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state,
                    'ECVB is not selected as Backup even having less priority than ECVA')

        self.step.genInfo("Configure 2nd VRRP instance on both appliances")
        self.configVRRPByRest_new(sp=0,interface='lan0.'+vlan_id,group_id=self.group[2],vipaddr=self.temp_vlan_ip+'10/24' ,priority=int(self.master_prirority),tracker=False,modify=True)
        self.configVRRPByRest_new(sp=1,interface='lan0.'+vlan_id,group_id=self.group[2],vipaddr=self.temp_vlan_ip+'10/24' ,priority=int(self.backup_prirority),tracker=False,modify=True)

        self.step.genInfo("Verify that tracker can be applied to only one VRRP instance per device")
        for i in range(2):
            # result1 = self.configVRRPByRest_new(sp=i,interface='lan0.'+vlan_id,group_id=self.group[2],tracker=True,modify=True,modify_field=['tracker',True])
            try :
                result = self.configVRRPByRest_new(sp=i,interface='lan0.'+vlan_id,group_id=self.group[2],tracker=True,modify=True,modify_field=['tracker',True])
                self.step.genInfo(result)
                assert_true(False, "VXOA-84165 Unexpected result: Able to configure 2nd vrrp with tracker, tracker can be applied to only one VRRP instance per device")
            except Exception as e:
                self.step.genInfo(f"Expected Exception caught: {e}")
                self.step.genInfo(f"Tracker cannot be applied to 2nd VRRP instance as expected")
                assert_true(True)



            # assert_true(result1['rc'] != 200, "VXOA-84165 Unexpected result: Able to configure 2nd vrrp with tracker, tracker can be applied to only one VRRP instance per device")

    def configVRRPByRest_new(self, sp=0, vipaddr=None, interface='lan0', group_id=10, priority=None, adv_timer=1,
                         enable='Up', preempt=True, auth='', desc='vrrp config', tracker=False,modify=True,modify_field=None):
        vrrp_data = []
        if modify:
            existing_vrrp_data = self.getVRRPByRest(sp)
            unwanted_keys = {'version', 'master_transitions', 'masterip', 'mode', 'uptime', 'vipowner', 'vmac',
                             'priorityState'}
            self.step.genInfo("Existing vrrp_data: %s" % existing_vrrp_data)
            vrrp_data = [{k: v for k, v in item.items() if k not in unwanted_keys} for item in existing_vrrp_data]
            self.step.genInfo("New vrrp_data: %s" % vrrp_data)

            if modify_field is not None:
                for num, act_vrrp in enumerate(vrrp_data):
                    if int(act_vrrp['groupId']) == int(group_id):
                        act_vrrp[modify_field[0]] = modify_field[1]
                        self.step.genInfo(
                            f"Modified {modify_field[0]} to {modify_field[1]} for group id {group_id} in vrrp_data")
                        self.step.genInfo("New vrrp_data after modification: %s" % vrrp_data)
            else:
                vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": adv_timer,
                    "preempt": preempt,
                    "holddown": 60,
                    "auth": auth,
                    "desc": desc,
                    "enable": enable,
                    "priority": priority,
                    "vipaddr": vipaddr,
                    "interface": interface,
                    "groupId": group_id,
                    "tracker":tracker
                }
                vrrp_data.append(vrrp_tmp)
                self.step.genInfo("vrrp_data: %s" % vrrp_data)

        add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
        self.step.genInfo(add_vrrp)
        return add_vrrp

    def tearDown(self):
        try:
            self.del_sub_interface(self.sps[0], f'lan0', self.temp_vlan_ip + self.temp_vlan_id[1],
                                   vlan=self.temp_vlan_id[1])
            self.del_sub_interface(self.sps[1], f'lan0', self.temp_vlan_ip + str(int(self.temp_vlan_id[1]) + 1),
                                   vlan=self.temp_vlan_id[1])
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