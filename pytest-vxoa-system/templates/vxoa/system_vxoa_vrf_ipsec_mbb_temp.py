from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.generatetraffic import createSpecificTgInfos
from api.common.vrcli import *

class SystemVxoaVrfIpsecMbbTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for IPsec make before break feature
    author: Anil Rao
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.vr_names = self.drive_data['vr_names']
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.step.genInfo("self.vrs %s" % self.vrs)

        self.VR1_G1 = self.tb_params["VR1-G1"]
        self.VR1_G2 = self.tb_params["VR1-G2"]
        self.VR2_G1 = self.tb_params["VR2-G1"]
        self.VR2_G2 = self.tb_params["VR2-G2"]

        self.ecva_lan2_ip = self.drive_data['appliance_ip'][0]
        self.ecvb_lan2_ip = self.drive_data['appliance_ip'][1]

        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.traffic_dst3 = self.drive_data['traffic_dst'][2]

        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]

        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.Catchall = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.exchangeMode = self.drive_data['exchangeMode']
        self.appliances = self.drive_data["appliances"]
        self.ipsec_password = self.drive_data["ipsec_password"][0]
        self.tunnel_ip_vr = self.drive_data["tunnel_ip_vr"]
        self.tg_ip_nw = self.drive_data["tg_ip_nw"]
        self.ipsec_ecva = self.drive_data["ipsec_name"][0]
        self.ipsec_ecvb = self.drive_data["ipsec_name"][1]
        self.ipsec_vr1 = self.drive_data["ipsec_name"][2]
        self.ipsec_vr2 = self.drive_data["ipsec_name"][3]
        self.tunnel_name1_ikev1 = self.drive_data["ipsec_name"][4]
        self.tunnel_name2_ikev1 = self.drive_data["ipsec_name"][5]
        self.ipsec_profile = self.drive_data["ipsec_profile"][0]
        self.vti_ip_appliance = self.drive_data["vti_ip_appliance"]

        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.apply_vrf_interface3 = self.drive_data["apply_vrf_interface"][2]
        self.blue_segment = self.drive_data['all_segments'][0]
        self.red_segment = self.drive_data['all_segments'][1]
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]
        self.interface_type = self.drive_data['interface_type']
        self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_dst1, self.traffic_dst2, self.traffic_dst3]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.src_sess3 = self.tgs[2]['tgsess']
        self.all_src_sess.append(self.src_sess3)
        self.src_ip3 = self.tgs[2]['datapath_ip']
        self.dst_sess1 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[3]['datapath_ip']
        self.dst_sess2 = self.tgs[4]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[4]['datapath_ip']
        self.dst_sess3 = self.tgs[5]['tgsess']
        self.all_dst_sess.append(self.dst_sess3)
        self.dst_ip3 = self.tgs[5]['datapath_ip']

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def set_label(self, data={}):
        '''
        This method is used to post interface labels data to Orchestrator
        :param data: Interface labels data
        :return: None
        '''
        if data == {}:
            data={"wan":{"1":{"name":"MPLS1","active":'true',"topology":0}, "2":{"name":"INET1","active":'true',"topology":0},
                         "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS2","active":'true',"topology":0},
                         "7":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        self.step.genInfo("Waiting for interface labels to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Interface labels applied successfully to Appliances")

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        :return: list of label ids
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids

    def edit_tunnel_settings(self, wan_labelid=None, mode='ipsec_udp', ike_rekey_timer=60, ipsec_rekey_timer=60, pfs_enable=True, exchangeMode="main", ipsec_rekey_lifebytes=0, pfs_group="14", ike_version=1):
        '''
        This method is used to modify the tunnel settings for wan labels
        eg url: https://<redacted-ip>:443/gms/rest/overlayManagerProperties
        :param mode: tunnel mode of wan label - ipsec/ipsec_dup
        :return: None
        '''
        self.step.genStep("Get tunnel settings for all labels")
        self.tunnel_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.tunnel_settings['settings'][wan_labelid]['mode'] = mode
        self.tunnel_settings['settings'][wan_labelid]['ikeLifetime'] = ike_rekey_timer
        self.tunnel_settings['settings'][wan_labelid]['lifetime'] = ipsec_rekey_timer
        self.tunnel_settings['settings'][wan_labelid]['pfs'] = pfs_enable
        self.tunnel_settings['settings'][wan_labelid]['exchangeMode'] = exchangeMode
        self.tunnel_settings['settings'][wan_labelid]['lifebytes'] = ipsec_rekey_lifebytes
        self.tunnel_settings['settings'][wan_labelid]['pfsgroup'] = pfs_group
        self.tunnel_settings['settings'][wan_labelid]['ikeVersion'] = ike_version
        self.tunnel_settings['overwriteExistingTunnels'] = True

        self.step.genStep("Post tunnel settings {} mode, {} ike_timer, {} ipsec_timer, pfs mode {}, exchangeMode {}, lifebytes {}, pfsgroup {}, ikeVersion {} for label_id {}".format(mode, ike_rekey_timer, ipsec_rekey_timer, pfs_enable, exchangeMode, ipsec_rekey_lifebytes, pfs_group, ike_version, wan_labelid))
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.tunnel_settings)
        self.step.genInfo("Waiting for tunnel settings to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Tunnel settings applied successfully to Appliances")

    def tunnel_down(self, sp=None, tunnel_name=None):
        """
        This method is used to bring the tunnel down
        :param src:
        :param tunnel_name:
        :return:
        """
        global tunnel_id
        tunnels_data = applianceGetBySp(RestURL.TUNNELS, sp)
        for tunnel_key, tunnel_dict_value in list(tunnels_data.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                tunnel_id = tunnel_key
                break
        if tunnel_id is not None:
            self.step.genInfo("Get the data for {}".format(tunnel_id))
            tunnel_data = applianceGetBySp(RestURL.TUNNELS_ID %tunnel_id, sp)
            tunnel_data['admin'] = 'down'
            self.step.genStep("Bring the tunnel down for {}".format(tunnel_id))
            appliancePostBySp(RestURL.TUNNELS_ID %tunnel_id, tunnel_data, sp)
            self.step.genStep("Wait for 30 secs for the tunnel to get down")
            time.sleep(30)
        else:
            return False

    def tunnel_up(self, sp=None, tunnel_name=None, ike_rekey_timer=60, ipsec_rekey_timer=60):
        """
        This method is used to bring the tunnel up
        :param src:
        :param tunnel_name:
        :param ike_rekey_timer:
        :param ipsec_rekey_timer:
        :return:
        """
        global tunnel_id
        tunnels_data = applianceGetBySp(RestURL.TUNNELS, sp)
        for tunnel_key, tunnel_dict_value in list(tunnels_data.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                tunnel_id = tunnel_key
                break
        if tunnel_id is not None:
            self.step.genInfo("Get the data for {}".format(tunnel_id))
            tunnel_data = applianceGetBySp(RestURL.TUNNELS_ID %tunnel_id, sp)
            tunnel_data['admin'] = 'up'
            tunnel_data['ipsec']['ike_lifetime'] = ike_rekey_timer
            tunnel_data['ipsec']['lifetime'] = ipsec_rekey_timer
            self.step.genStep("Bring back the tunnel up for {}".format(tunnel_id))
            appliancePostBySp(RestURL.TUNNELS_ID % tunnel_id, tunnel_data, sp)
            self.step.genStep("Wait for 120 secs for the tunnel to come up")
            time.sleep(120)
        else:
            return False

    def verify_tunnel_settings(self, tunnels_alias=[], oper_status=None, admin_status=None, mode=None):
        '''
        This method is used to verify operation status, admin status and mode
        :param tunnels_alias: list of tunnel aliases from appliance A and appliance B
        :param oper_status: "Up - Active", checking for "Up - " in output since operStatus can be "Up - Idle" also
        :param admin_status: "up"
        :param mode: "ipsec"
        :return: None
        '''
        flag = 0
        tunnels_data = getGmsRestSession(GmsRestURL.GMS_PHYSICAL_TUNNEL)
        for tun_alias in tunnels_alias:
            for app_dict_key, app_dict_value in list(tunnels_data.items()):
                for tun_id_key, tun_id_value in list(app_dict_value.items()):
                    if tun_id_value['alias'] == tun_alias:
                        if oper_status in tun_id_value['operStatus'] and tun_id_value['adminStatus']==admin_status and tun_id_value['mode']==mode:
                            flag=1
                        else:
                            flag=0
                            self.step.genInfo("operStatus: {}, adminStatus: {}, mode: {}".format(tun_id_value['operStatus'], tun_id_value['adminStatus'], tun_id_value['mode']))
                        break
        assert flag == 1, "Verification of Tunnel settings failed for {} and {}".format(tunnels_alias[0], tunnels_alias[1])

    def verify_mbb_ike(self, src=None, tunnel_name=None, ike_rekey_timer=None, ipsec_rekey_timer=None):
        '''
        This method is used to verify Make Before Break feature for IPsec
        :param tunnel_name: tunnel alias name
        :param ike_rekey_timer: rekey timer for IKE sas
        :param ipsec_rekey_timer: rekey timer for IPSEC(child-a) sas
        :return:
        '''
        global during_ike_rekey_param, after_ike_rekey_param, step4_during_ike_rekey_param
        during_ike_flag = 0
        after_ike_flag = 0
        self.step.genInfo("enter shell prompt before calling ike rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        before_ike_rekey_param, before_ipsec_rekey_param = self.ike_rekey_params(tunnel_name=tunnel_name)
        self.step.genInfo("closing {} session after ike rekey params method".format(self.spa_session))
        self.spa_session.close()
        try:
            self.init_seq_num = before_ike_rekey_param[0][0]
            self.init_child_sa_seq_num = before_ipsec_rekey_param[-1][0]
            self.init_in_hex = before_ipsec_rekey_param[-1][2]
            self.init_out_hex = before_ipsec_rekey_param[-1][3]
        except Exception as e:
            self.step.genWarning("Exception: {}".format(e))

        self.step.genInfo("wait for 35 mins for ike rekey, before calling ike rekey params method")
        time.sleep(2100)
        self.step.genInfo("enter shell prompt before calling ike rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        for i in range(int((ike_rekey_timer)*60/3)):
            during_ike_rekey_param, during_ipsec_rekey_param = self.ike_rekey_params(tunnel_name=tunnel_name)
            if during_ike_rekey_param[0][0] != self.init_seq_num:
                self.step2_ike_seq_num = during_ike_rekey_param[0][0]
                self.step2_ipsec_seq_num = during_ipsec_rekey_param[-1][0]
                self.step2_ipsec_state = during_ipsec_rekey_param[-1][1]
                self.step2_ipsec_in_hex = during_ipsec_rekey_param[-1][2]
                self.step2_ipsec_out_hex = during_ipsec_rekey_param[-1][3]
                assert self.init_seq_num != self.step2_ike_seq_num, "Verification of ike MBB during rekey failed"
                for tup in during_ike_rekey_param:
                    if self.step2_ike_seq_num in tup:
                        if tup[1] == 'ESTABLISHED':
                            during_ike_flag = 1
                            break
                self.step.genStep("Verification of ike make before break passed")
                break
            else:
                self.step.genStep("{}th try: Wait for 3 sec and re-check ike rekey".format(i+1))
                time.sleep(3)
        self.step.genInfo("closing {} session after ike rekey params method".format(self.spa_session))
        self.spa_session.close()

        if (self.init_child_sa_seq_num != self.step2_ipsec_seq_num) and (self.init_in_hex != self.step2_ipsec_in_hex) and (
                self.init_out_hex != self.step2_ipsec_out_hex) and (self.step2_ipsec_state == 'INSTALLED'):
            after_ike_flag = 1
            self.step.genStep("Verification of ike make before break after ike and ipsec rekey passed")

        assert during_ike_flag==after_ike_flag==1, "Verification of ike make before break failed"

    def verify_ipsec_rekey(self, src=None, tunnel_name=None, ipsec_retry_count=None):
        '''
        This method is used to verify IPsec rekeying based on lifebytes
        :param src: appliance on which ipsec rekey is to be verififed
        :param tunnel_name: tunnel alias name
        :param ipsec_retry_count: retry count for rekey of IPSEC(child-a) sas
        :return:
        '''
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        ike_rekey_params_before, ipsec_rekey_params_before = self.ike_rekey_params(tunnel_name=tunnel_name)
        self.step.genInfo("closing {} session after ike rekey params method".format(self.spa_session))
        self.spa_session.close()
        try:
            self.step1_child_sa_seq_num = ipsec_rekey_params_before[-1][0]
            self.step1_in_hex = ipsec_rekey_params_before[-1][2]
            self.step1_out_hex = ipsec_rekey_params_before[-1][3]
        except Exception as e:
            self.step.genWarning("Exception: {}".format(e))

        self.step.genInfo("wait for 35 mins for ipsec rekey")
        time.sleep(2100)
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        for i in range(int((ipsec_retry_count) * 60 / 3)):
            ike_rekey_params_after, ipsec_rekey_params_after = self.ike_rekey_params(tunnel_name=tunnel_name)
            if ipsec_rekey_params_after[-1][0] != self.step1_child_sa_seq_num:
                self.step.genStep("Verify tunnels are ESTABLISHED with new ipsec sas")
                try:
                    self.step3_ike_tun_state = ike_rekey_params_after[0][1]
                    self.step3_child_sa_state = ipsec_rekey_params_after[-1][1]
                    self.step3_in_hex = ipsec_rekey_params_after[-1][2]
                    self.step3_out_hex = ipsec_rekey_params_after[-1][3]
                except Exception as e:
                    self.step.genWarning("Exception: {}".format(e))
                break
            else:
                self.step.genStep("{}th try: Wait for 3 sec and re-check ipsec rekey".format(i + 1))
                time.sleep(3)
        self.step.genInfo("closing {} session after ike/ipsec rekey params method".format(self.spa_session))
        self.spa_session.close()
        self.step.genStep("step3_ike_tun_state : {}".format(self.step3_ike_tun_state))
        self.step.genStep("step3_child_sa_state : {}".format(self.step3_child_sa_state))
        assert self.step3_ike_tun_state == 'ESTABLISHED', "Verification of ipsec MBB after rekey failed"
        assert self.step3_child_sa_state == 'INSTALLED', "Verification of ipsec MBB after rekey failed"
        assert ((self.step3_in_hex != self.step1_in_hex) and (self.step3_out_hex != self.step1_out_hex)), "Verification of ipsec MBB after rekey failed"

    def verify_ike_rekey(self, src=None, tunnel_name=None, ike_rekey_timer=None):
        '''
        This method is used to verify IKE rekey for IKEv2
        :param src: appliance on which ipsec rekey is to be verified
        :param tunnel_name: tunnel alias name
        :param ike_rekey_timer: rekey timer for IKE sas
        :return:
        '''
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        ike_rekey_params_before, ipsec_rekey_params_before = self.ike_rekey_params(tunnel_name=tunnel_name)
        self.step.genInfo("closing {} session after ike rekey params method".format(self.spa_session))
        self.spa_session.close()
        try:
            self.step1_ike_seq_num = ike_rekey_params_before[0][0]
        except Exception as e:
            self.step.genWarning("Exception: {}".format(e))

        self.step.genInfo("wait for 35 mins for ike rekey")
        time.sleep(2100)
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        for i in range(int((ike_rekey_timer) * 60 / 3)):
            ike_rekey_params_during, ipsec_rekey_params_during = self.ike_rekey_params(tunnel_name=tunnel_name)
            if ike_rekey_params_during[0][0] != self.step1_ike_seq_num:
                self.step.genStep("Verify tunnels are ESTABLISHED with new ike sas and with same ipsec sas")
                ike_rekey_params_after, ipsec_rekey_params_after = self.ike_rekey_params(tunnel_name=tunnel_name)
                try:
                    self.step3_ike_tun_state = ike_rekey_params_after[0][1]
                    self.step3_child_sa_state = ipsec_rekey_params_after[-1][1]
                except Exception as e:
                    self.step.genWarning("Exception: {}".format(e))
                break
            else:
                self.step.genStep("{}th try: Wait for 3 sec and re-check ike rekey".format(i + 1))
                time.sleep(3)
        self.step.genInfo("closing {} session after ike/ipsec rekey params method".format(self.spa_session))
        self.spa_session.close()
        self.step.genStep("step3_ike_tun_state : {}".format(self.step3_ike_tun_state))
        self.step.genStep("step3_child_sa_state : {}".format(self.step3_child_sa_state))
        assert self.step3_ike_tun_state == 'ESTABLISHED', "Verification of ike tunnel state after IKE rekey failed"
        assert self.step3_child_sa_state == 'INSTALLED', "Verification of ipsec sas tunnel state after IKE rekey failed"

    def ike_rekey_params(self, tunnel_name=None):
        '''
        This method evaluates sequence number and state of Tunnel before and after ike rekey
        :param tunnel_name:
        :return:
        '''
        global child_sa_details
        swanctl_output = self.spa_session.execute("swanctl --list-sas")
        seq_num_state = re.findall(r"{}:\s+#(\d+),\s+(\b[A-Z]+\b)".format(tunnel_name), swanctl_output)
        swanctl_output_foreach_tunnel = swanctl_output.split(tunnel_name)
        for i in range(len(swanctl_output_foreach_tunnel)):
            child_sa_details = re.findall(r"child-a:\s+#(\d+),\s+\w+\s+\d,\s+(\b[A-Z]+\b),.*\s+installed.*\s+in\s+([a-f|0-9]+),.*\s+out\s+([a-f|0-9]+)", swanctl_output_foreach_tunnel[i])
            if child_sa_details != []:
                break

        return seq_num_state, child_sa_details

    def flap_tunnel(self, sp=None, tunnel_name=None):
        """
        This method is used to bring the tunnel down and up
        :param src:
        :param tunnel_name:
        :return:
        """
        global tunnel_id
        tunnels_data = applianceGetBySp(RestURL.TUNNELS, sp)
        for tunnel_key, tunnel_dict_value in list(tunnels_data.items()):
            if tunnel_dict_value['alias'] == tunnel_name:
                tunnel_id = tunnel_key
                break
        if tunnel_id is not None:
            self.step.genInfo("Get the data for {}".format(tunnel_id))
            tunnel_data = applianceGetBySp(RestURL.TUNNELS_ID %tunnel_id, sp)
            tunnel_data['admin'] = 'down'
            self.step.genInfo("Bring the tunnel down for {}".format(tunnel_id))
            appliancePostBySp(RestURL.TUNNELS_ID %tunnel_id, tunnel_data, sp)
            self.step.genInfo("Wait for 10 secs for the tunnel to get down")
            time.sleep(10)
            tunnel_data['admin'] = 'up'
            self.step.genInfo("Bring back the tunnel up for {}".format(tunnel_id))
            appliancePostBySp(RestURL.TUNNELS_ID % tunnel_id, tunnel_data, sp)
            self.step.genInfo("Wait for 60 secs for the tunnel to come up")
            time.sleep(90)
        else:
            return False

    def get_flow_details(self, sp=None, port=None, src_ip=None, dst_ip=None, end_time=None, protocol=None):
        '''
        This method is used to get flow details for ended flows
        :param sp:
        :param port:
        :param src_ip:
        :param dst_ip:
        :return:
        '''
        flows_rest = applianceGetBySp(RestURL.ENDED_FLOWS % end_time, sp)['flows']
        self.flows = []
        self.flows = [x for x in flows_rest if str(port) in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
                    [x[9], x[16]])]
        if protocol != None:
            self.flows = [x for x in self.flows if protocol == x[26]]
        flow = sorted(self.flows, key=lambda x: x[0])[0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configVRDisablePaging(self, vrsess):
        self.step.genInfo("Disabling paging on VR")
        vrsess.execute("end")
        vrsess.execute("terminal length 0")
        vrsess.execute("wr mem")

    def configCryptoVR(self,vr_session,remote_ip,key,isakmp_profile):

        cmd_list =['conf t',
                'crypto isakmp policy 1',
                "encr aes",
                "authentication pre-share",
                "group 2",
                "lifetime 21600",
                "crypto isakmp key "+key+" address "+remote_ip,
                "crypto isakmp keepalive 10 10 periodic",
                "crypto isakmp profile " + isakmp_profile,
                "keyring default",
                "self-identity address",
                "match identity address "+remote_ip+(" 255.255.255.255"),
                "crypto ipsec transform-set strong esp-aes esp-md5-hmac",
                "mode tunnel",
                "crypto ipsec transform-set strong1 esp-aes esp-sha-hmac",
                "mode tunnel",
                "crypto ipsec profile VTI",
                "set security-association lifetime seconds 21600",
                "set transform-set strong strong1",
                "set isakmp-profile "+isakmp_profile,
                "responder-only",
                "end"]
        self.configVR(vr_session,cmd_list=cmd_list)

    def configIpsecTunnelVR(self, vr_session, tunnel_name, tunnel_ip, local_ip, remote_ip, ipsec_profile=None):
        if ipsec_profile == None:
            ipsec_profile = "VTI"
        cmd_list1 = ["conf t",
                     "no interface "+tunnel_name]
        self.configVR(vr_session, cmd_list1)

        time.sleep(3)

        cmd_list = ["conf t",
                     "interface "+tunnel_name,
                     "ip address "+tunnel_ip+ (" 255.255.255.0"),
                     "tunnel source "+local_ip,
                     "tunnel mode ipsec ipv4",
                     "tunnel destination "+remote_ip,
                     "tunnel protection ipsec profile {}".format(ipsec_profile),
                     "end"]
        self.configVR(vr_session,cmd_list)

    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec", tunnel_up_check=True):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        if tunnel_up_check:
            assert_true("Up - Active" in output, "Ipsec tunnel is not up")
        else:
            assert_false("Up - Active" in output, "Ipsec tunnel is still up")

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")
        session.execute("write")

    def add_route_vrf(self, sps=None, prefix=("0.0.0.0/0"), nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY",
                      vrf="Default"):
        self.step.genStep("Adding route for vrf %s" % vrf)
        if sps is None:
            sps = self.sps
        vrf_id = self.get_segment_id(segment=vrf)
        route_data = {
            "prefix": {
                prefix: {
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": "Automation",
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            }
        }
        tail_url = RestURL.VRF_SUBNETS3_CONFIGURED % str(vrf_id)
        list(map(lambda x: appliancePostBySp(tail_url, route_data, x), sps))
        self.step.genInfo("route added for vrf %s" % vrf)

    def createIpsecTunnelCLI(self, spsession, tunnel_name="", s_ip="", d_ip="", key=""):
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(15)
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel %s ipsec ike-version 1" % tunnel_name)
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def edit_3rd_party_tunnel_settings(self, sp=None, tunnel_name=None, ike_version=1, ike_rekey_timer=60, ipsec_rekey_timer=60, pfs_enable=True, exchange_mode="main", ipsec_rekey_lifebytes=0, pfs_group="14", pre_shared_key='ecorg'):
        '''
        This method is used to modify the 3rd party tunnel settings in appliances
        eg url: https://<redacted-ip>:443/vmrX3lyGTabULtBAQSlRtA/rest/json/thirdPartyTunnels/config
        :return: None
        '''
        if sp == None:
            sp = self.sp1
        if tunnel_name == None:
            tunnel_name = self.ipsec_ecva
        if ike_version == 2:
            exchange_mode = "aggressive"
        self.step.genStep("Get passthrough tunnels data from which 3rd party IKE/IPSec parameters to be configured")
        passthrough_tunnels_data = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, sp)
        for k, v in passthrough_tunnels_data.items():
            if v['alias'] == tunnel_name:
                v['ipsec']['ike_version'] = ike_version
                v['ipsec']['ike_lifetime'] = ike_rekey_timer
                v['ipsec']['lifetime'] = ipsec_rekey_timer
                v['ipsec']['pfs'] = pfs_enable
                v['ipsec']['exchange_mode'] = exchange_mode
                v['ipsec']['lifebytes'] = ipsec_rekey_lifebytes
                v['ipsec']['pfsgroup'] = pfs_group
                v['presharedkey'] = pre_shared_key

        self.step.genStep("Post tunnel settings {} ike_timer, {} ipsec_timer, pfs mode {}, exchangeMode {}, lifebytes {}, pfsgroup {}, ikeVersion {}, pre_shared_key {} for tunnel {}".format(ike_rekey_timer, ipsec_rekey_timer, pfs_enable, exchange_mode, ipsec_rekey_lifebytes, pfs_group, ike_version, pre_shared_key, self.ipsec_ecva))
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, passthrough_tunnels_data, sp)
        self.step.genInfo("Waiting for tunnel settings to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Tunnel settings applied successfully to Appliances")

    def verify_3rd_party_ike_rekey(self, src=None, tunnel_name=None, ike_rekey_timer=None):
        '''
        This method is used to verify IKE rekey for 3rd party tunnels
        :param src: appliance on which ipsec rekey is to be verified
        :param tunnel_name: tunnel alias name
        :param ike_rekey_timer: rekey timer for IKE sas
        :return:
        '''
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        ike_rekey_params_before, ipsec_rekey_params_before = self.ike_rekey_params(tunnel_name=tunnel_name)
        self.step.genInfo("closing {} session after ike rekey params method".format(self.spa_session))
        self.spa_session.close()
        try:
            self.step1_ike_seq_num = ike_rekey_params_before[0][0]
        except Exception as e:
            self.step.genWarning("Exception: {}".format(e))

        self.step.genInfo("wait for 35 mins for ike rekey")
        time.sleep(2100)
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        for i in range(int((ike_rekey_timer) * 60 / 5)):
            ike_rekey_params_during, ipsec_rekey_params_during = self.ike_rekey_params(tunnel_name=tunnel_name)
            if ike_rekey_params_during[0][0] != self.step1_ike_seq_num:
                self.step.genStep("Verify tunnels are ESTABLISHED with new ike sas")
                ike_rekey_params_after, ipsec_rekey_params_after = self.ike_rekey_params(tunnel_name=tunnel_name)
                try:
                    self.step3_ike_tun_state = ike_rekey_params_after[0][1]
                    self.step3_child_sa_state = ipsec_rekey_params_after[-1][1]
                except Exception as e:
                    self.step.genWarning("Exception: {}".format(e))
                break
            else:
                self.step.genStep("{}th try: Wait for 5 sec and re-check ike rekey".format(i + 1))
                time.sleep(5)
        self.step.genInfo("closing {} session after ike/ipsec rekey params method".format(self.spa_session))
        self.spa_session.close()

        assert self.step3_ike_tun_state == 'ESTABLISHED', "Verification of ike tunnel state after IKE rekey failed"
        assert self.step3_child_sa_state == 'INSTALLED', "Verification of ipsec sas tunnel state after IKE rekey failed"

    def verify_3rd_party_ipsec_rekey(self, src=None, tunnel_name=None, ipsec_retry_count=None):
        '''
        This method is used to verify IPsec rekeying for 3rd party tunnels
        :param src: appliance on which ipsec rekey is to be verififed
        :param tunnel_name: tunnel alias name
        :param ipsec_retry_count: retry count for rekey of IPSEC(child-a) sas
        :return:
        '''
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        ike_rekey_params_before, ipsec_rekey_params_before = self.ike_rekey_params(tunnel_name=tunnel_name)
        self.step.genInfo("closing {} session after ike rekey params method".format(self.spa_session))
        self.spa_session.close()
        try:
            self.step1_child_sa_seq_num = ipsec_rekey_params_before[-1][0]
            self.step1_in_hex = ipsec_rekey_params_before[-1][2]
            self.step1_out_hex = ipsec_rekey_params_before[-1][3]
        except Exception as e:
            self.step.genWarning("Exception: {}".format(e))

        self.step3_child_sa_state = self.step1_child_sa_seq_num
        self.step3_in_hex = self.step1_in_hex
        self.step3_out_hex = self.step1_out_hex
        self.step.genInfo("wait for 35 mins for ike rekey")
        time.sleep(2100)
        self.step.genInfo("enter shell prompt before calling ike/ipsec rekey params method")
        self.spa_session = ApplianceSession(src, ssh_private_key=None)
        applianceCliToShell(self.spa_session)
        for i in range(int((ipsec_retry_count) * 60 / 3)):
            ike_rekey_params_during, ipsec_rekey_params_during = self.ike_rekey_params(tunnel_name=tunnel_name)
            if ipsec_rekey_params_during[-1][0] != self.step1_child_sa_seq_num:
                self.step.genStep("Verify tunnels are ESTABLISHED with new ipsec sas")
                ike_rekey_params_after, ipsec_rekey_params_after = self.ike_rekey_params(tunnel_name=tunnel_name)
                try:
                    self.step3_child_sa_state = ipsec_rekey_params_after[-1][1]
                    self.step3_in_hex = ipsec_rekey_params_after[-1][2]
                    self.step3_out_hex = ipsec_rekey_params_after[-1][3]
                except Exception as e:
                    self.step.genWarning("Exception: {}".format(e))
                break
            else:
                self.step.genStep("{}th try: Wait for 3 sec and re-check ipsec rekey".format(i + 1))
                time.sleep(3)
        self.step.genInfo("closing {} session after ike/ipsec rekey params method".format(self.spa_session))
        self.spa_session.close()
        assert self.step3_child_sa_state == 'INSTALLED' or 'REKEYING', "Verification of ipsec MBB after rekey failed"
        assert ((self.step3_in_hex != self.step1_in_hex) and (self.step3_out_hex != self.step1_out_hex)), "Verification of ipsec MBB after rekey failed"

    def delete_static_routes(self, sp, vrf="Default"):
        '''
        This method is used to delete static routes from appliances
        :param sp:
        :param vrf:
        :return:
        '''
        vrf_id = self.get_segment_id(segment=vrf)
        json_data = {}
        rest_url = RestURL.SUBNETS3_CONFIGURED + "/vrfs/" + str(vrf_id)
        appliancePostBySp(rest_url, json_data, sp)
        self.step.genStep("Wait for 15 sec until static routes are removed")
        time.sleep(15)

    def delete_ipsec_tunnel_VR(self,vr_session,tunnel_name):
        '''
        This method is used to remove ipsec tunnel in VR
        :param vr_session:
        :param tunnel_name:
        :return:
        '''
        cmd_list1 = ["conf t",
                     "no interface "+tunnel_name]
        self.configVR(vr_session, cmd_list1)

    def delete_crypto_VR(self,vr_session,remote_ip,key, isakmp_profile=""):
        '''
        This method is used to delete crypto configs on VR
        :param vr_session:
        :param remote_ip:
        :param key:
        :param isakmp_profile:
        :return:
        '''

        cmd_list =['conf t',
                'no crypto isakmp policy 1',
                "no crypto isakmp key "+key+" address "+remote_ip,
                "no crypto isakmp keepalive",
                'no crypto ipsec profile VTI',
                "no crypto isakmp profile "+isakmp_profile,
                "no crypto ipsec transform-set strong",
                "no crypto ipsec transform-set strong1",
                "end"]
        self.configVR(vr_session,cmd_list=cmd_list)

    def get_tunnel_id_using_alias(self, sp=None, tunnel_name=None):
        '''
        This method returns the tunnel ID using tunnel alias
        :param sp:
        :param tunnel_name:
        :return:
        '''
        if sp == None:
            sp = self.sp1
        if tunnel_name == None:
            tunnel_name = self.ipsec_ecva
        self.step.genStep("Get passthrough tunnels data from which 3rd party IKE/IPSec parameters to be configured")
        passthrough_tunnels_data = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, sp)
        for k, v in passthrough_tunnels_data.items():
            if v['alias'] == tunnel_name:
                return k

    def delete_3rd_party_tunnel(self, sp=None, tunnel_id=None):
        if sp == None:
            sp = self.sp1
        if tunnel_id is not None:
            tail_url = RestURL.THIRD_PARTY_TUNNELS_CONFIG + "/" + tunnel_id
            applianceRestDeleteBySp(tail_url, sp)
            self.step.genStep("Wait for 15 sec until 3rd party tunnels are removed")
            time.sleep(15)
        else:
            self.step.genStep("Tunnel ID can't be none")

    def config_crypto_IKEv2_VR(self, vr_session=None, peer_name=None, remote_ip=None, key=None, ipsec_profile=None):
        '''
        This method is used to configure IKEv2/IPsec on VR
        :param vr_session:
        :param peer_name:
        :param remote_ip:
        :param key:
        :return:
        '''

        cmd_list =['conf t',
                'ip access-list extended SITE1-SITE2-CACL',
                "permit ip any any",
                "crypto ikev2 proposal PROP-SITE2",
                "encryption aes-cbc-256",
                "integrity sha512",
                "group 14",
                "crypto ikev2 policy POL-SITE2",
                "proposal PROP-SITE2",
                "crypto ikev2 keyring KR-1",
                "peer " + peer_name,
                "address " + remote_ip,
                "pre-shared-key " + key,
                "crypto ikev2 profile SITE2-PROFILE",
                "match identity remote address " + remote_ip + (" 255.255.255.255"),
                "authentication local pre-share",
                "authentication remote pre-share",
                "keyring local KR-1",
                "crypto ipsec transform-set SITE2-TS esp-aes esp-sha384-hmac",
                "mode tunnel",
                "crypto ipsec profile " + ipsec_profile,
                "set transform-set SITE2-TS",
                "set pfs group14",
                "set ikev2-profile SITE2-PROFILE",
                "responder-only",
                "crypto map CMAP-SITE2 10 ipsec-isakmp",
                "set peer " + remote_ip,
                "set transform-set SITE2-TS",
                "set pfs group14",
                "set ikev2-profile SITE2-PROFILE",
                "match address SITE1-SITE2-CACL",
                "end"]
        self.configVR(vr_session, cmd_list=cmd_list)

    def delete_crypto_VR_v2(self, vr_session, ipsec_profile):
        '''
        This method is used to delete IKEv2 crypto configs on VR
        :param vr_session:
        :param ipsec_profile:
        :return:
        '''

        cmd_list =['conf t',
                'no ip access-list extended SITE1-SITE2-CACL',
                "no crypto map CMAP-SITE2 10 ipsec-isakmp",
                "no crypto ipsec profile " + ipsec_profile,
                'no crypto ipsec transform-set SITE2-TS',
                "no crypto ikev2 profile SITE2-PROFILE",
                "no crypto ikev2 keyring KR-1",
                "no crypto ikev2 policy POL-SITE2",
                "no crypto ikev2 proposal PROP-SITE2",
                "end"]
        self.configVR(vr_session,cmd_list=cmd_list)

    def create_ikev2_ipsec_tunnel_cli(self, spsession, tunnel_name="", s_ip="", d_ip="", key="", ike_rekey_timer=30, ipsec_lifebytes=0, ipsec_rekey_timer=30, enable_state="enable", pfs_group=14, dh_group=14):
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(15)
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel {0} alias {0}".format(tunnel_name))
        spsession.execute("interface tunnel %s ipsec ike-version 2" % tunnel_name)
        spsession.execute("interface tunnel {} ipsec ike-lifetime {}".format(tunnel_name, ike_rekey_timer))
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel {} ipsec ike-id-remote {}".format(tunnel_name, d_ip))
        spsession.execute("interface tunnel {} ipsec ike-auth-algo sha512".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec ike-crypto-algo aes256".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec auth-algorithm sha384".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec crypto-algorithm default".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec lifebyte {}".format(tunnel_name, ipsec_lifebytes))
        spsession.execute("interface tunnel {} ipsec lifetime {}".format(tunnel_name, ipsec_rekey_timer))
        spsession.execute("interface tunnel {} ipsec pfs {}".format(tunnel_name, enable_state))
        spsession.execute("interface tunnel {} ipsec pfsgroup {}".format(tunnel_name, pfs_group))
        spsession.execute("interface tunnel {} ipsec dhgroup {}".format(tunnel_name, dh_group))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan", vrf_name="Default",zone_name="Default"):
        vrf_id=self.get_segment_id(vrf_name)
        zone_id=self.get_zone_id_vrf(vrf_name,zone_name)
        self.step.genInfo("Zone Id of VRf Name %s is %d" % (vrf_name,zone_id))
        #interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel VR2_IPSEC2
        spsession.execute("no interface %s virtual vti" % (vti_interface))
        time.sleep(10)
        spsession.execute(("interface %s virtual vti ipaddress %s netmask 255.255.255.0 tunnel %s") % (vti_interface, local_ip, ipsec_tunnel))
        spsession.execute(
            "internal set modify - /net/if2/config/virtual/vti/%s/vrf_id value uint16 %d" % (vti_interface, vrf_id))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/zone value uint16 %d" % (vti_interface, int(zone_id)))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/side value string %s" % (vti_interface, interface_type))
        spsession.execute("wr m")
        time.sleep(15)

    def deleteVTIInterfaceCLI(self, spsession, vti_interface=""):
        spsession.execute("interface %s shutdown" % vti_interface)
        spsession.execute("no interface %s virtual vti" % vti_interface)

    def verifyVTIInterface(self, spsession, vti_interface="", ip_address=""):
        actual_got = 0
        for i in range(5):
            output = spsession.execute("sh interfaces %s" % vti_interface)
            lines = output.splitlines()
            actual_got = 0
            for line in lines:
                if ('ip address' in line.lower() or 'ipv4 address' in line.lower()) and ip_address in line.lower():
                    actual_got = actual_got + 1
                if 'link up' in line.lower() and "yes" in line.lower():
                    actual_got = actual_got + 1
            if actual_got == 2:
                break
            else:
                time.sleep(3)
        assert_true(actual_got == 2)
