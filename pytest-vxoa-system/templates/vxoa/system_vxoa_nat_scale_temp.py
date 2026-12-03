import lab_credentials
import random
import threading
import sys
from retry import retry
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
#from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
#from templates.vxoa.system_vxoa_ospf_vrf_temp import SystemVxoaOspfVrf

class SystemVxoaNATScaleTemp(SystemVxoaTemp, TestCase):
    """
    NAT scale Automation temp file.
    Spirent methods, flow verification, NAT rules config methods.
    author: jkumar

     Topology:
        ---------
        Spirent STC v3 ---------------ecva1------------tn------------ecvb---------------- -----------Spirent STC v2
        create 24 streams          24 subinterface            24 subinterface                   create 24 streams
        with 256/26 rules          256/512/16 rules           (inbound cases 16/intf)           with 256/26 rules
        with specfis IPs                                                                         with specfis IPs

       Following is the high level IP subnet planning for traffic, it will change based on the NAT TC Under test.
       --------------------------------------------------------------------
       14->10.14.X.X    15->10.15.X.X   16->10.16.X.X   17->10.17.X.X
       -------------------------------------------------------------------------
                STC1			EC-A1			EC-B		STC2
	        src    dst		src 	dst		src  dst	src   dst
          --------------------------------------------------------
            14	   16		15(SR)	17		15	17		15	17

        Note:no of rules/streams varies as for TC.
    """
    def init(self):
        self.gmsrest = GmsRest()
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = ApMgmGlobals.getallAppliance()
        self.sth = __import__('sth')
        self.spsessions = []
        for sp in self.sps:
            if "a1" in sp['name']:
                self.appliance_a1 = sp
                self.app_sess = ApMgmGlobals.getApplianceByIndex("a1")
                self.app_sess_a1 = ApplianceSession(sp)
                self.spsessions.append(self.app_sess_a1)
            if "a2" in sp['name']:
                self.appliance_a2 = sp
                self.app_sess = ApMgmGlobals.getApplianceByIndex("a2")
                self.app_sess_a2 = ApplianceSession(sp)
                self.spsessions.append(self.app_sess_a2)
            if "b" in sp['name']:
                self.appliance_b = sp
                self.app_sess = ApMgmGlobals.getApplianceByIndex("b")
                self.app_sess_b = ApplianceSession(sp)
                self.spsessions.append(self.app_sess_b)
        self.nepk_a1 = self.gmsrest.getAppliancesNepk(self.appliance_a1['name'])
        self.nepk_a2 = self.gmsrest.getAppliancesNepk(self.appliance_a2['name'])
        self.nepk_b = self.gmsrest.getAppliancesNepk(self.appliance_b['name'])
        self.lanInterfaceName = "lan0"
        self.vlanIdStart = 100
        self.spirent1 = self.drive_data['spirent1'][0]
        self.spirent2 = self.drive_data['spirent2'][0]
        self.spirent3 = self.drive_data['spirent3'][0]
        self.port_handle = None
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': False,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                            "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.subinterface_ip_address = self.get_subinterface_ip_address(self.lanInterfaceName, self.appliance_a1)
        self.source_address, self.snat, self.dnat, self.dest_address = self.get_interface_address_for_spirent(
            self.subinterface_ip_address)
        self.dest_subinterface_ip_address = self.get_subinterface_ip_address(self.lanInterfaceName, self.appliance_b)
        self.source_network_address, self.snat_network_address, self.dnat_network_address, self.dest_network_address = \
            self.get_network_address_for_flow_verfication(
            self.subinterface_ip_address)
        self.no_of_flows_to_verify=7
        self.dest_port= 4000
        self.dpat_port = 5000
        self.src_port_start = "3000"
        self.dest_port_start = str(self.dest_port)
        self.dpat_port_start = str(self.dpat_port)
        self.tx_rx_action = "to_" +self.appliance_b['name']+"_Catchall"

    def create_device_on_spirent(self,spirent1=None,spirent2=None):
        if spirent1 is None:
            spirent1=self.spirent1
        if spirent2 is None:
            spirent2=self.spirent2
        port_handle = self.spirent_connect_reserve(spirent1,spirent2)
        return port_handle

    def scale_out_branch_nat_rules(self,lanInterfaceName=None,vlanIdStart=None,count=None,sp=None,
                                   direction=None,TDPort=False,SNAT=False,DNAT=False,
                                   source_ntwk_address=None,translated_source_ntwk_address=None,
                                   translated_destination_ntwk_address=None,destination_ntwk_address=None,
                                   no_of_interfacs=None,dest_port=None,translated_dest_port=None,priority=10):
        if dest_port is None:
            dest_port  = self.dest_port
        if translated_dest_port is None:
            translated_dest_port = self.dpat_port
        # priority = 10
        prio = {}
        for i in range(no_of_interfacs):
            source_ntwk_addres = source_ntwk_address[i]
            translated_source_ntwk_addres = translated_source_ntwk_address[i]
            translated_destination_ntwk_addres = translated_destination_ntwk_address[i]
            destination_ntwk_addres = destination_ntwk_address[i]
            self.step.genStep("create NAT rules on interface:%s with Network Address source_address:%s, destination_address:%s  translated_source_address:%s, "
                              "translated_destination_address:%s TDPort:%s Direction:%s" % ("lan0."+str(vlanIdStart),
                source_ntwk_addres,destination_ntwk_addres, translated_source_ntwk_addres if SNAT else None,
                translated_destination_ntwk_addres if DNAT else None,translated_dest_port if TDPort else None,direction))

            source_address_range = list(ipaddress.ip_network(source_ntwk_addres+'/22').hosts())[3:]
            destination_address = list(ipaddress.ip_network(destination_ntwk_addres+'/22').hosts())[3:]
            translated_source_address = list(ipaddress.ip_network(translated_source_ntwk_addres+'/22').hosts())[3:]
            translated_destination_address = list(ipaddress.ip_network(translated_destination_ntwk_addres+'/22').hosts())[3:]
            for i in range(0,count):
                prio[str(priority)]= {
                    "dir": direction,
                    "enable": True,
                    "comment": "",
                    "gms_marked": False,
                    "match": {
                      "intf": lanInterfaceName+"."+str(vlanIdStart) if lanInterfaceName != "any" else "any",
                      "proto": "any",
                      "src_subnet": str(source_address_range[i])+"/32",
                      "dst_subnet": str(destination_address[i])+"/32",
                      "dst_port": dest_port+i
                    },
                    "set": {
                          "trans_src":  str(translated_source_address[i])+"/32" if SNAT else "",
                          "trans_dst": str(translated_destination_address[i])+"/32" if DNAT else "",
                          "trans_dport": translated_dest_port+i if TDPort == True else ""
                    }
                  }
                priority += 1
            vlanIdStart += 1
        nat_rule_data = {}
        nat_rule_data['map1'] = {'prio': prio}
        self.step.genInfo("NAT Rules post data: %s" % nat_rule_data)
        appliancePostBySp(RestURL.NAT_SET_MAPS, nat_rule_data, sp)
        time.sleep(60)

    def config_2_nat_rule_for_cleanup(self,sp=None):
        self.step.genStep("Creating 2 rules to clear scale config")
        nat_rule_data={
            "map1": {
                "prio": {
                    "10": {
                        "comment": "",
                        "dir": "outbound",
                        "enable": True,
                        "gms_marked": False,
                        "match": {
                            "intf": "lan0.100",
                            "proto": "tcp",
                            "src_subnet": (lab_credentials.get('ip_2112') + "/24"),
                            "dst_subnet": (lab_credentials.get('ip_2111') + "/24"),
                            "dst_port": "2000-2009"
                        },
                        "set": {
                            "trans_src": (lab_credentials.get('ip_0012') + "/24"),
                            "trans_dst": (lab_credentials.get('ip_2112') + "/24"),
                            "trans_dport": "120-129"
                        }
                    },
                    "20": {
                        "comment": "",
                        "dir": "inbound",
                        "enable": True,
                        "gms_marked": False,
                        "match": {
                            "intf": "any",
                            "proto": "tcp",
                            "src_subnet": (lab_credentials.get('ip_2117') + "/24"),
                            "dst_subnet": (lab_credentials.get('ip_2653') + "/24"),
                            "dst_port": "200-240"
                        },
                        "set": {
                            "trans_src": (lab_credentials.get('ip_0134') + "/24"),
                            "trans_dst": (lab_credentials.get('ip_2654') + "/24"),
                            "trans_dport": "150-190"
                        }
                    }
                }
            }
        }
        appliancePostBySp(RestURL.NAT_SET_MAPS, nat_rule_data, sp)
        time.sleep(240)

    def get_subinterface_ip_address(self,laninterfacename, sp):
        json_data_of_sub_interface = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for mIf in json_data_of_sub_interface['modeIfs']:
            if mIf['ifName'] == laninterfacename:
                subinterface_iprange = []
                for subinterface in mIf["applianceIPs"]:
                    #self.step.genStep("IP->%s Mask->%s" % (subinterface['ip'],subinterface['mask']))
                    subinterface_iprange.append(subinterface['ip'])
                break
        #consdiring only suninterface address
        #self.step.genStep(subinterface_iprange[1:])
        return subinterface_iprange[1:]

    def configureSubInterfaceOnAppliance(self, interface_name=None, num=24, vlanIdStart=100,
                                           sp=None,ip_nw_starts_from=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        octects = ip_nw_starts_from.split(".")
        map(str,octects)
        self.step.genInfo("configuring sub interfaces")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(0,num):
                    vlan_ip = octects[0]+"."+octects[1]+"."+str(i*4)+"."+octects[3]
                    vlan_id = str(vlanIdStart+i)
                    subInterface_data = {}
                    subInterface_data["ip"] = vlan_ip
                    subInterface_data["mask"] = 22
                    subInterface_data["vlan"] = vlan_id
                    subInterface_data["subif"] = None
                    subInterface_data["wanNexthop"] = ""
                    subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                    subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                    subInterface_data["dhcp"] = False
                    subInterface_data["harden"]= 0
                    subInterface_data["zone"] = 0
                    subInterface_data["behindNAT"] = "none"
                    subInterface_data["label"] = ""
                    subInterface_data["maxBW"] = {}
                    logger.info(subInterface_data)
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])

    def removeNATrules(self):
       applianceRestDeleteBySp(RestURL.NAT_MAPS_MAPNAME % 'map1', self.appliance_a1)

    def spirent_create_device(self,port_handle,ip_address_list,gateway_ip_addr_list,no_of_interfacs=None,count=None):
        if no_of_interfacs is None:
            no_of_interfacs = self.no_of_interfacs
        if count is None:
            count = self.count
        for i in range(no_of_interfacs):
            self.step.genStep("creating Device %s" % i)
            device_ret0 = self.sth.emulation_device_config(
                mode='create',
                ip_version='ipv4',
                encapsulation='ethernet_ii_vlan',
                port_handle=port_handle,
                vlan_user_pri='7',
                vlan_cfi='0',
                # vlan_id='100',
                vlan_id=str(self.vlanIdStart + i),
                vlan_tpid='33024',
                vlan_id_repeat_count='0',
                vlan_id_stack_count='1',
                vlan_id_step='0',
                router_id_step=(lab_credentials.get('ip_0001')),
                # name='Device_1',
                name='Device_' + str(i),
                router_id=(lab_credentials.get('ip_2997')),
                # count='256',
                count=str(count),
                enable_ping_response='1',
                # mac_addr='00:10:94:00:1a:08',
                mac_addr='00:'+port_handle[-1]+'0:94:00:' + str(hex(i)[-1:]) + 'a:08',
                mac_addr_step='00:00:00:00:00:01',
                use_default_phy_mac='false',
                # intf_ip_addr='<redacted-ip>',
                intf_ip_addr=str(ip_address_list[i]),
                intf_prefix_len='22',
                tos='192',
                resolve_gateway_mac='true',
                #gateway_mac='00:0c:29:d1:aa:91',
                stack_gateway_ip_repeat='0',
                # gateway_ip_addr='<redacted-ip>',
                gateway_ip_addr=str(gateway_ip_addr_list[i]),
                gateway_ip_addr_step=('0.0.0.0'),
                stack_gateway_ip_recycle_count='0',
                intf_ip_addr_step=(lab_credentials.get('ip_0001')),
                tos_type='tos',
                use_ip_addr_range_gateway='false');
            status = device_ret0['status']
            device_handle = device_ret0['handle'].split()[0]
            #device_list.append(device_handle)
            if (status == '0'):
                self.step.genInfo("run self.sth.emulation_device_config failed")
                self.step.genInfo(device_ret0)
            else:
                self.step.genInfo("***** run self.sth.emulation_device_config successfully")
            nh_arp_status = self.sth.arp_control(
                port_handle=port_handle,
                arp_target='device',
                wait='true',
                handle=device_handle,
                arpnd_report_retrieve=1,
                arp_cache_retrieve=1)
            time.sleep(2)
            status = nh_arp_status['status']
            if (status == '0'):
                self.step.genInfo("run sth.arp_control failed ")
                self.step.genInfo(nh_arp_status)
                assert_true(False)
            else:
                self.step.genInfo("***** run sth.arp_control successfully")
                self.step.genInfo(nh_arp_status)

    def spirent_create_traffic(self,port_handle,ip_address_list,dest_address_list,gateway_ip_addr_list,src_port='3000',
                               dst_port='4000',no_of_interfacs=None,count=None,stream=None):
        if no_of_interfacs is None:
            no_of_interfacs=self.no_of_interfacs
        if count is None:
            count=self.count
        for i in range(no_of_interfacs):
            streamblock_ret1 = self.sth.traffic_config(
                mode='create',
                port_handle=port_handle,
                l2_encap='ethernet_ii_vlan',
                l3_protocol='ipv4',
                l4_protocol='tcp',
                tcp_ack_flag='1',
                tcp_ecn_echo_flag='0',
                tcp_cwr_flag='0',
                tcp_ack_num='234567',
                tcp_fin_flag='0',
                tcp_syn_flag='0',
                tcp_urg_flag='0',
                tcp_rst_flag='0',
                tcp_checksum='0',
                tcp_src_port=src_port,
                tcp_seq_num='123456',
                tcp_data_offset='5',
                tcp_window='4096',
                tcp_urgent_ptr='0',
                tcp_psh_flag='0',
                tcp_reserved='0',
                tcp_dst_port=dst_port,
                ip_id='0',
                ip_ttl='255',
                ip_hdr_length='5',
                ip_protocol='6',
                ip_src_addr=str(ip_address_list[i]),
                ip_dst_addr=str(dest_address_list[i]),
                ip_fragment_offset='0',
                mf_bit='0',
                reserved='0',
                ip_fragment='1',
                ip_tos_field='0',
                ip_mbz='0',
                ip_precedence='0',
                ip_src_repeat_count='0',
                ip_src_step=(lab_credentials.get('ip_0001')),
                ip_src_count=str(count),
                ip_src_mode='increment',
                ip_src_mask=('255.255.255.255'),
                ip_dst_mode='increment',
                ip_dst_mask=('255.255.255.255'),
                ip_dst_count=str(count),
                ip_dst_repeat_count='0',
                ip_dst_step=(lab_credentials.get('ip_0001')),
                tcp_src_port_step='1',
                tcp_src_port_repeat_count='0',
                tcp_src_port_mode='increment',
                tcp_src_port_count=str(count),
                tcp_dst_port_step='1',
                tcp_dst_port_repeat_count='0',
                tcp_dst_port_mode='increment',
                tcp_dst_port_count=str(count),
                mac_src_count=str(count),
                mac_src_mode='increment',
                mac_src_mask='00:00:FF:FF:FF:FF',
                mac_src2_mask='00:00:FF:FF:FF:FF',
                mac_src_repeat_count='0',
                mac_src='00:'+port_handle[-1]+'0:94:00:' + str(hex(i)[-1:]) + 'a:08',
                eth_preamble='55555555555555d5',
                # mac_dst='00:0c:29:d1:aa:91',
                mac_dst='00:00:01:00:00:01',
                vlan_user_priority='0',
                vlan_id=str(self.vlanIdStart + i),
                vlan_cfi='0',
                vlan_tpid='33024',
                enable_custom_pfc='0',
                enable_control_plane='0',
                name='StreamBlock_' + str(i),
                length_mode='fixed',
                endpoint_map='one_to_one',
                traffic_pattern='pair',
                l3_length='110',
                fill_type='constant',
                fill_value='0',
                frame_size='1280',
                enable_stream_only_gen='1',
                traffic_state='1',
                high_speed_result_analysis='1',
                custom_pfc_pri='0',
                disable_signature='0',
                fcs_error='0',
                tx_port_sending_traffic_to_self_en='false',
                inter_stream_gap='12',
                inter_stream_gap_unit='bytes',
                pkts_per_burst='1',
                burst_loop_count='30',
                transmit_mode='continuous',
                rate_percent='2',
                mac_discovery_gw=str(gateway_ip_addr_list[i]),
                enable_stream='false');
            status = streamblock_ret1['status']
            if (status == '0'):
                self.step.genInfo("run sth.traffic_config failed")
                self.step.genInfo(streamblock_ret1)
                assert_true(False)
            else:
                self.step.genInfo("***** run sth.traffic_config successfully")
                self.step.genInfo(
                    "*** Generated Raw stream for %s:%s -> %s:%s***" % (ip_address_list[i],src_port,
                                                                        dest_address_list[i],dst_port))
                if stream == True:
                    return streamblock_ret1['stream_id']
                ##############################################################
                # start traffic
                ##############################################################

    def spirent_start_traffic(self,port_handle):
        traffic_ctrl_ret = self.sth.traffic_control(
            port_handle=port_handle[0],
            action='run',
            db_file=0);
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("run sth.traffic_control failed")
            self.step.genInfo(traffic_ctrl_ret)
            assert_true(False)
        else:
            self.step.genInfo("Started traffic on spirent on port %s" % port_handle[0])
            self.step.genInfo("***** run sth.traffic_control successfully")
        time.sleep(5)
        traffic_ctrl_ret = self.sth.traffic_control(
            port_handle=port_handle[1],
            action='run',
            db_file=0);
            # duration=100);
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("run sth.traffic_control failed")
            self.step.genInfo(traffic_ctrl_ret)
            assert_true(False)
        else:
            self.step.genInfo("Started traffic on spirent on port %s" % port_handle[1])
            self.step.genInfo("***** run sth.traffic_control successfully")

    def verifyFlowDetail(
            self,
            netpk=None,
            src=None,
            dst=None,
            protocol=None,
            multiple_details=False,
            expected_flow_details=None,
            uptime=None,
            section='General',
            sub_section=None,
            flow_field=None,
            value=None,
            dest_port=None):
        """
                Verify flow detail for specific flows
                if multiple_details is True, user has to provide details in following format (example)
                expected_flow_details = [
                                        {'section' : 'General',
                                         'sub_section' : 'Segments',
                                         'flow_field' : 'Source Segment',
                                         'value' : 'red'
                                        },
                                        {'section' : 'NAT',
                                         'sub_section' : 'LAN SNAT',
                                         'flow_field' : 'NAT IP',
                                         'value' : '<redacted-ip>'
                                        }]
        """
        self.step.genStep("Fetching Flow with src and dst ip")
        if uptime is None:
            uptime = "last1hr"
            # uptime = "last1hr|term1hr"
        if src and dst:
            self.url = "flow?nePk=" + netpk + "&&ip1=" + src + "&&&ip2=" + dst + "&&&ipEitherFlag=true&portEitherFlag=false&&&&&&protocol=" + \
                       protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        if src and dst and dest_port:
            self.url = "flow?nePk=" + netpk + "&&ip1=" + src + "&&&ip2=" + dst + "&port2=" + str(dest_port) +"&&&ipEitherFlag=false&portEitherFlag=false&&&&&&protocol=" + \
                       protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"

        #"&port2=" + dest_port
        for i in range(3):
            self.step.genStep(self.url)
            self.af1 = getGmsRestSession(self.url)
            #self.step.genInfo(self.af1)
            fl_lst = [x for x in self.af1["flows"] if src and dst in x]
            #self.step.genInfo(fl_lst)
            if len(fl_lst) >= 1:
                for i in fl_lst:
                    if dst in i:
                        id = i[0]
                        seq = i[1]
                        break
                    else:
                        return False
                self.getflowurl = "flow/flowDetails2?nePk=" + netpk + \
                                  "&id=" + str(id) + "&seq=" + str(seq)
                flow_detail_list = getGmsRestSession(self.getflowurl)
                self.step.genInfo("Actual Route section details:%s Actual NAT section Details: %s" % (flow_detail_list[0]['General']['Route'],
                                                                        flow_detail_list[3]['NAT']))
                flow_detail = {}
                for i in flow_detail_list:
                    flow_detail.update(i)
                self.step.genInfo(
                    "expected_flow_details:%s  " %
                    expected_flow_details)
                if multiple_details:
                    assert expected_flow_details is not None, "A list of flow details(dictionary) expected"
                    for details in expected_flow_details:
                        self.found = False
                        try:
                            act_details = flow_detail[details['section']]
                            # self.step.genInfo("actual details: %s" % act_details)
                            act1_details = act_details[details['sub_section']]
                            for i in act1_details:
                                if str(
                                        details['value']) in str(
                                    i.get(
                                        details['flow_field'])):
                                    self.step.genInfo(
                                        "Required flow Detail for specific flow found")
                                    self.step.genInfo(
                                        "Actual Value-> %s : Expected-> %s" %
                                        (i.get(
                                            details['flow_field']),
                                         details['value']))
                                    self.found = True
                                    break
                            if not (self.found):
                                self.step.genInfo(
                                    "Following flow Detail for specific flow not found")
                                self.step.genInfo(str(details))
                                return False
                        except KeyError as e:
                            self.step.genInfo(
                                "Following flow Detail for specific flow not found")
                            self.step.genInfo(str(details))
                            self.step.genInfo(e)
                            return False
                    return True
                else:
                    assert sub_section is not None, "Please provide valid sub_section"
                    assert flow_field is not None, "Please provide valid flow_field"
                    assert value is not None, "Please provide valid value to be verified"
                    act_details = flow_detail[section]
                    if act_details[sub_section][flow_field] == value:
                        self.step.genInfo(
                            "Required flow Detail for specific flow found")
                        return True
                    else:
                        self.step.genInfo(
                            "Required flow Detail for specific flow not found")
                        return False
            else:
                self.step.genInfo("Flow not found")
                self.step.genInfo("Retrying to find Flow")
            return False

    def get_interface_address_for_spirent(self,subinterface_ip_address):
        src_address = []
        dest_address = []
        snat = []
        dnat = []
        for ip in subinterface_ip_address:
            octets = ip.split(".")
            octets[3] = '4'
            src_address.append(".".join(octets))
            octets[1] = str(int(octets[1]) + 1)
            snat.append(".".join(octets))
            octets[1] = str(int(octets[1]) + 1)
            dnat.append(".".join(octets))
            octets[1] = str(int(octets[1]) + 1)
            dest_address.append(".".join(octets))
        return src_address,snat,dnat,dest_address

    def get_network_address_for_flow_verfication(self,subinterface_ip_address):
        src_address = []
        dest_address = []
        snat = []
        dnat = []
        for ip in subinterface_ip_address:
            octets = ip.split(".")
            octets[3] = '0'
            src_address.append(".".join(octets))
            octets[1] = str(int(octets[1]) + 1)
            snat.append(".".join(octets))
            octets[1] = str(int(octets[1]) + 1)
            dnat.append(".".join(octets))
            octets[1] = str(int(octets[1]) + 1)
            dest_address.append(".".join(octets))
        return src_address, snat, dnat, dest_address

    def spirent_connect_reserve(self,spirent1,spirent2):
        ##############################################################
        # config the parameters for the logging
        ##############################################################
        test_sta = self.sth.test_config(
            log='1',
            logfile='nat_scale_256_1_logfile',
            log_level='7');

        status = test_sta['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.test_config failed")
            self.step.genInfo(test_sta)
            assert_true(False)
        else:
            self.step.genInfo("***** run self.sth.test_config successfully")

        ##############################################################
        # config the parameters for optimization and parsing
        ##############################################################

        test_ctrl_sta = self.sth.test_control(
            action='enable');

        status = test_ctrl_sta['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.test_control failed")
            self.step.genInfo(test_ctrl_sta)
            assert_true(False)
        else:
            self.step.genInfo("***** run self.sth.test_control successfully")

        ##############################################################
        # connect to chassis and reserve port list
        ##############################################################
        i = 0
        device = spirent1
        port_list = ['1/1']
        port_handle = []
        intStatus = self.sth.connect(
            device=device,
            port_list=port_list,
            break_locks=1,
            offline=0)
        status = intStatus['status']
        if (status == '1'):
            for port in port_list:
                port_handle.append(intStatus['port_handle'][device][port])
                # self.step.genInfo("\n reserved ports", port, ":", port_handle[i])
                i += 1
        else:
            self.step.genInfo("\nFailed to retrieve port handle!\n")
            self.step.genInfo(port_handle)
            assert_true(False)
        device = spirent2
        port_list = ['1/1']
        intStatus = self.sth.connect(
            device=device,
            port_list=port_list,
            break_locks=1,
            offline=0)
        status = intStatus['status']
        if (status == '1'):
            for port in port_list:
                port_handle.append(intStatus['port_handle'][device][port])
                # print("\n reserved ports", port, ":", port_handle[i])
                i += 1
        else:
            self.step.genInfo("\nFailed to retrieve port handle!\n")
            self.step.genInfo(port_handle)
            assert_true(False)
        ##############################################################
        # interface config
        ##############################################################

        int_ret0 = self.sth.interface_config(
            mode='config',
            port_handle=port_handle[0],
            create_host='false',
            intf_mode='ethernet',
            phy_mode='copper',
            scheduling_mode='PORT_BASED',
            port_loadunit='PERCENT_LINE_RATE',
            port_load='2',
            enable_ping_response='0',
            control_plane_mtu='1500',
            flow_control='false',
            autonegotiation_role_enable='1',
            speed='ether100',
            data_path_mode='normal',
            autonegotiation='1',
            duplex='full',
            autonegotiation_role='master');
        status = int_ret0['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.interface_config failed")
            self.step.genInfo(int_ret0)
            assert_true(False)
        else:
            self.step.genInfo("***** run self.sth.interface_config successfully")
        int_ret1 = self.sth.interface_config(
            mode='config',
            port_handle=port_handle[1],
            create_host='false',
            intf_mode='ethernet',
            phy_mode='copper',
            scheduling_mode='PORT_BASED',
            port_loadunit='PERCENT_LINE_RATE',
            port_load='2',
            enable_ping_response='0',
            control_plane_mtu='1500',
            flow_control='false',
            autonegotiation_role_enable='1',
            speed='ether100',
            data_path_mode='normal',
            autonegotiation='1',
            duplex='full',
            autonegotiation_role='master');
        status = int_ret1['status']
        if (status == '0'):
            self.step.genInfo("run self.sth.interface_config failed")
            self.step.genInfo(int_ret1)
            assert_true(False)
        else:
            self.step.genInfo("***** run self.sth.interface_config successfully")
            self.step.genInfo("connected to spirent: %s and spirent:%s " % (spirent1,spirent2))
        return port_handle

    def spirent_verify_traffic_stats(self, port_handle):
        traffic_results_ret1 = self.sth.interface_stats(
            port_handle=port_handle[0],
            properties=['gen.tx_generator_sig_frame_count', 'ana.rx_sig_count']);

        status = traffic_results_ret1['status']
        if (status == '0'):
            self.step.genInfo("run sth.traffic_stats failed")
            self.step.genInfo(traffic_results_ret1)
        else:
            self.step.genInfo("***** run sth.traffic_stats successfully, and results is:")
            self.step.genInfo(traffic_results_ret1)

        traffic_results_ret2 = self.sth.interface_stats(
            port_handle=port_handle[1],
            properties=['gen.tx_generator_sig_frame_count', 'ana.rx_sig_count']);
        status = traffic_results_ret2['status']
        if (status == '0'):
            self.step.genInfo("run sth.traffic_stats failed")
            self.step.genInfo(traffic_results_ret2)
        else:
            self.step.genInfo("***** run sth.traffic_stats successfully, and results is:")
            self.step.genInfo(traffic_results_ret2)
        diff1 = int(traffic_results_ret1['tx_generator_sig_frame_count'])-int(traffic_results_ret2['rx_sig_count'])
        diff2 = int(traffic_results_ret2['tx_generator_sig_frame_count']) - int(traffic_results_ret1['rx_sig_count'])
        self.step.genInfo("packet diff Direction-1:%s" % diff1)
        self.step.genInfo("packet diff Direction-2:%s" % diff2)
        percentage_diff1 = diff1/int(traffic_results_ret1['tx_generator_sig_frame_count']) * 100
        percentage_diff2 = diff2 / int(traffic_results_ret2['tx_generator_sig_frame_count']) * 100
        self.step.genInfo("percentage diff Direction-1:%s" % percentage_diff1)
        self.step.genInfo("percentage diff Direction-2:%s" % percentage_diff2)
        assert_true(percentage_diff1 < 0.1 and percentage_diff2 < 0.1)

    def spirent_cleanup(self,port_handle):
        ##############################################################
        # clean up the session, release the ports reserved and cleanup the dbfile
        ##############################################################
        cleanup_sta = self.sth.cleanup_session(
            port_handle=port_handle,
            reset='1',
            clean_dbfile='1');

        status = cleanup_sta['status']
        if (status == '0'):
            self.step.genInfo("run sth.cleanup_session failed")
            self.step.genInfo(cleanup_sta)
        else:
            self.step.genInfo("***** run sth.cleanup_session successfully")
        self.step.genInfo("**************Finish***************")
    def spirent_clear_stats(self):
        traffic_ctrl_ret = self.sth.traffic_control(
            port_handle=self.port_handle,
            db_file=0,
            action='clear_stats');
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("run sth.traffic_control clear_stats failed")
            self.step.genInfo(traffic_ctrl_ret)
        else:
            self.step.genInfo("clear_stats traffic on spirent on port %s" % self.port_handle)
            self.step.genInfo("***** run clear_stats sth.traffic_control successfully")

    def spirent_stop_traffic(self,port_handle=None):
        if port_handle == None:
            port_handle= self.port_handle
        traffic_ctrl_ret = self.sth.traffic_control(
            port_handle=self.port_handle[0],
            db_file=0,
            action='stop');
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("stop sth.traffic_control failed")
            self.step.genInfo(traffic_ctrl_ret)
        else:
            self.step.genInfo("stoped traffic on spirent on port %s" % self.port_handle)
            self.step.genInfo("***** stop sth.traffic_control successfully")
        time.sleep(3)
        traffic_ctrl_ret = self.sth.traffic_control(
            port_handle=self.port_handle[1],
            db_file=0,
            action='stop');
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("stop sth.traffic_control failed")
            self.step.genInfo(traffic_ctrl_ret)
        else:
            self.step.genInfo("stoped traffic on spirent on port %s" % self.port_handle)
            self.step.genInfo("***** stop sth.traffic_control successfully")

    def spirent_remove_traffic_config(self):
        traffic_ctrl_ret = self.sth.traffic_control(
            port_handle="all",
            db_file=0,
            action='destroy');
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("stop sth.traffic_control failed")
            self.step.genInfo(traffic_ctrl_ret)
        else:
            self.step.genInfo("removed traffic config on spirent on port %s" % self.port_handle)
            self.step.genInfo("***** destroy sth.traffic_streams successfully")

    def cleanup(self):
        #self.removeNATrules()
        try:
            self.spirent_stop_traffic()
            for port_handle in self.port_handle:
                self.spirent_cleanup(port_handle)
            self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])
            self.step.genStep("del sth module")
            del self.sth
            sys.modules.pop('sth')
        except Exception as e:
            self.step.genWarning("Exception while cleaning up spirent & resetting flows: %s" % e)
        finally:
            self.step.genStep("Closing appliance sessions")
            list(map(lambda x: x.close(), [self.app_sess_a1, self.app_sess_a2, self.app_sess_b]))
            self.step.genInfo("Closed all appliance sessions")
        time.sleep(60)

    def verify_flow_details_with_threads(self,nepk=None, SNAT=None, DNAT=None, DPAT=None, direction=None,HA=False,
                                         zones=None,action="Allow",uptime=None,LAN=False,source_network_address=None,
                                         snat_network_address=None,dnat_network_address=None,
                                         dest_network_address=None,no_of_interfacs=None,count=None,dest_port=None):
        if nepk == None:
            nepk = self.nepk_a1
        if no_of_interfacs is None:
            no_of_interfacs = self.no_of_interfacs
        if count is None:
            count = self.count
        if dest_port is None and DPAT and direction == "outbound":
            dest_port = self.dpat_port
        elif dest_port is None:
            dest_port = self.dest_port
        # snat verification need source address,snat,dest_address
        threads = list()
        zone=None
        self.verify_list =[]
        for i in range(no_of_interfacs):
            source_address = list(ipaddress.ip_network(source_network_address[i] + '/22').hosts())[3:]
            snat = list(ipaddress.ip_network(snat_network_address[i] + '/22').hosts())[3:]
            dest_address = list(ipaddress.ip_network(dest_network_address[i] + '/22').hosts())[3:]
            dnat = list(ipaddress.ip_network(dnat_network_address[i] + '/22').hosts())[3:]
            #verify_list+str(i) = []
            self.step.genStep("create and start thread %d." % i)
            if zones != None:
                zone=zones[i]
            x = threading.Thread(target=self.thread_flow_verfiy,
                                 args=(nepk,source_address, snat, dest_address, dnat, SNAT, DNAT, DPAT, direction,HA,
                                       zone,action,uptime,LAN,count,dest_port,self.verify_list))
            threads.append(x)
            x.start()
            time.sleep(5)
        time.sleep(90)
        for index, thread in enumerate(threads):
            self.step.genStep("before joining thread %d." % index)
            thread.join()
        self.step.genStep("flow verify list;%s length:%s excepted:%s" % (self.verify_list,len(self.verify_list),
                                                                         (no_of_interfacs * self.no_of_flows_to_verify)))
        if False in self.verify_list or len(self.verify_list) != no_of_interfacs * self.no_of_flows_to_verify:
            assert_true(False)
        self.step.genStep("Verified flows succesfully")

    def thread_flow_verfiy(self,nepk, source_address, snat, dest_address, dnat, SNAT, DNAT, DPAT, direction,HA,zones,
                           action,uptime,LAN,count,dest_port,verified_list):
        last_index = count - 1
        sub_sec = 'LAN'
        index_flows_verify = [0, last_index]
        for i in range(self.no_of_flows_to_verify-2):
            index_flows_verify.append(random.randint(1, last_index))
        logger.info(index_flows_verify)
        #verified_list = []
        # dest_port = self.dest_port
        for index in index_flows_verify:
            time.sleep(2)
            if SNAT and DNAT:
                expected_flow_details = [
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'NAT type',
                     'value': 'source-nat'
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'NAT direction',
                     'value': direction
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'Original IP',
                     'value': str(dest_address[index]) if HA else str(source_address[index])
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'NAT IP',
                     'value': str(dnat[index]) if HA else str(snat[index])
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT type',
                     'value': 'dest-nat'
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT direction',
                     'value': direction
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT IP',
                     'value': str(snat[index]) if HA else str(dnat[index])
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'Original IP',
                     'value': str(source_address[index]) if HA else str(dest_address[index])
                     }]
                if not LAN:
                    expected_flow_details.extend([{'section': 'General',
                     'sub_section': 'Route',
                     'flow_field': 'Tx Action',
                     'value': self.tx_rx_action
                     },
                    {'section': 'General',
                     'sub_section': 'Route',
                     'flow_field': 'Rx Action',
                     'value': self.tx_rx_action
                     }])
                else:
                    expected_flow_details.extend([{'section': 'General',
                                                   'sub_section': 'Route',
                                                   'flow_field': 'Tx Action',
                                                   'value': 'pass-through'
                                                   },
                                                  {'section': 'General',
                                                   'sub_section': 'Route',
                                                   'flow_field': 'Rx Action',
                                                   'value': 'pass-through'
                                                   }])
                if DPAT:
                    port_details =[{'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'Original Port',
                     'value': str(self.dpat_port+index)
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT Port',
                     'value': str(self.dest_port+index)
                     }]
                    expected_flow_details.extend(port_details)
                if zones != None:
                    zones_details=[{'section': 'General',
                     'sub_section': 'Security',
                     'flow_field': 'Action',
                     'value': action
                     },
                    {'section': 'General',
                     'sub_section': 'Security',
                     'flow_field': 'Source Zone',
                     'value': zones
                     },
                    {'section': 'General',
                     'sub_section': 'Security',
                     'flow_field': 'Dest Zone',
                     'value': zones
                     }]
                    expected_flow_details.extend(zones_details)
                    pass
                if HA==True and direction == "inbound":
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(dest_address[index]),
                        dst=str(snat[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details))

                elif direction == "inbound":
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(source_address[index]),
                        dst=str(dnat[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details))
                else:
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(snat[index]),
                        dst=str(dest_address[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details,uptime=uptime))
            elif SNAT:
                expected_flow_details = [
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'NAT type',
                     'value': 'source-nat'
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'NAT direction',
                     'value': direction
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'Original IP',
                     'value': str(source_address[index])
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' SNAT',
                     'flow_field': 'NAT IP',
                     'value': str(snat[index])
                     },
                    {'section': 'General',
                     'sub_section': 'Route',
                     'flow_field': 'Tx Action',
                     'value': self.tx_rx_action
                     },
                    {'section': 'General',
                     'sub_section': 'Route',
                     'flow_field': 'Rx Action',
                     'value': self.tx_rx_action
                     }]
                if direction == "inbound":
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(source_address[index]),
                        dst=str(dest_address[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details))
                else:
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(snat[index]),
                        dst=str(dest_address[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details))
            elif DNAT:
                self.step.genInfo("DNAT verifcation")
                expected_flow_details = [
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT type',
                     'value': 'dest-nat'
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT direction',
                     'value': direction
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'NAT IP',
                     'value': str(dnat[index])
                     },
                    {'section': 'NAT',
                     'sub_section': sub_sec +' DNAT',
                     'flow_field': 'Original IP',
                     'value': str(dest_address[index])
                     },
                    {'section': 'General',
                     'sub_section': 'Route',
                     'flow_field': 'Tx Action',
                     'value': self.tx_rx_action
                     },
                    {'section': 'General',
                     'sub_section': 'Route',
                     'flow_field': 'Rx Action',
                     'value': self.tx_rx_action
                     }]
                if direction == "inbound":
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(source_address[index]),
                        dst=str(dnat[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details))
                else:
                    verified_list.append(self.verifyFlowDetail(
                        netpk=nepk,
                        src=str(source_address[index]),
                        dst=str(dest_address[index]),
                        protocol='tcp',
                        multiple_details=True,dest_port=dest_port+index,
                        expected_flow_details=expected_flow_details))
        # return verified_list
    @retry(Exception, delay=30, tries=10)
    def verify_nat_rule_config_on_cli(self, sp_sess=None,direction="outbound",no_of_nat_rules=None):
        try:
            if no_of_nat_rules is None:
                no_of_nat_rules =  self.no_of_interfacs * self.count
            applianceCliToShell(sp_sess)
            if direction == "inbound":
                excepted = "in_rules " + str(no_of_nat_rules) + " (ena " + str(no_of_nat_rules)
            else:
                excepted = "out_rules " + str(no_of_nat_rules) + " (ena " + str(no_of_nat_rules)
            self.step.genStep(excepted)
            response = sp_sess.execute("tunbug nf9 | grep 'BRNAT Rules'")
            self.step.genStep(response)
            applianceShellToCli(sp_sess)
            #applianceShellToCli
            if excepted not in response:
                self.step.genStep("NAT rules not configured on CLI")
                assert_true(False)
        except Exception as e:
            raise e

    def config_vrrp_on_subinterfaces(self):
        self.vrrp_cfg = {}
        for sp, name in enumerate(self.sp_names):
            self.vrrp_cfg[str(sp)] = {}
            # self.vrrp_mfg[str(sp)] = {}
            for num in range(0, self.no_of_interfacs):
                vrrp_grp = num + 1
                vlan = self.vlanIdStart+num
                octets = self.source_network_address[num].split(".")
                octets[3] = '1'
                vrrp_vip=".".join(octets)
                vrrp_tmp_c = {
                    "group_id": vrrp_grp,
                    "interface": "lan0.%s" % vlan,
                    "enable": "Up",
                    "vipaddr": "%s" % vrrp_vip,
                    "adv_timer": 2 ,
                    "priority": 230 if sp == 0 else 200,
                    "preempt": True,
                    "auth": "abcdefg",
                    "desc": "%s.Default.%s" % (name, vrrp_grp)
                }
                self.vrrp_cfg[str(sp)][str(vrrp_grp)] = vrrp_tmp_c
            self.step.genInfo("self.vrrp_cfg: %s" % self.vrrp_cfg)
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            for key in self.vrrp_cfg[str(sp)]:
                exp_vrrp = self.vrrp_cfg[str(sp)][str(key)]
                vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": exp_vrrp['adv_timer'],
                    "preempt": exp_vrrp['preempt'],
                    "holddown": 10,
                    "auth": exp_vrrp['auth'],
                    "desc": exp_vrrp['desc'],
                    "enable": exp_vrrp['enable'],
                    "priority": exp_vrrp['priority'],
                    "vipaddr": exp_vrrp['vipaddr'],
                    "interface": exp_vrrp['interface'],
                    "groupId": exp_vrrp['group_id']
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.appliances[sp])
            self.step.genInfo(add_vrrp)

    def vrrp_gateway_address_for_spirent(self):
        gw_addr_vrrp = []
        for i in range(self.no_of_interfacs):
            octets = self.source_network_address[i].split(".")
            octets[3] = '1'
            gw_addr_vrrp.append( ".".join(octets))
        return gw_addr_vrrp
    def deleteVRRP(self,sp_sess=None,sp=0):
        self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[sp])
        sp_sess.execute('no cli session paging enable')
        output = sp_sess.execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                sp_sess.execute('no interface %s vrrp %s' % (row[0], row[1]))
        sp_sess.execute('wr m')

    def spirent_start_stream_traffic(self,stream_handle):
        traffic_ctrl_ret = self.sth.traffic_control(
            stream_handle=stream_handle,
            action='run',
            db_file=0);
        status = traffic_ctrl_ret['status']
        if (status == '0'):
            self.step.genInfo("run sth.traffic_control failed")
            self.step.genInfo(traffic_ctrl_ret)
            assert_true(False)
        else:
            self.step.genInfo("Started traffic on spirent on stream %s" % stream_handle)
            self.step.genInfo("***** run sth.traffic_control successfully")

    def scale_out_branch_nat_rules_update(self,lanInterfaceName=None,vlanIdStart=None,count=None,sp=None,
                                   direction=None,TDPort=False,SNAT=False,DNAT=False,
                                   source_ntwk_address=None,translated_source_ntwk_address=None,
                                   translated_destination_ntwk_address=None,destination_ntwk_address=None,
                                   no_of_interfacs=None,priority =None,dest_port=None,translated_dest_port=None):
        if dest_port is None:
            dest_port = self.dest_port
        if translated_dest_port is None:
            translated_dest_port = self.dpat_port
        # priority = 7000
        prio = {}
        for i in range(no_of_interfacs):
            source_ntwk_addres = source_ntwk_address[i]
            translated_source_ntwk_addres = translated_source_ntwk_address[i]
            translated_destination_ntwk_addres = translated_destination_ntwk_address[i]
            destination_ntwk_addres = destination_ntwk_address[i]
            self.step.genStep("create NAT rules with source_address:%s, destination_address:%s  translated_source_address:%s, "
                              "translated_destination_address:%s TDPort:%s" % (source_ntwk_addres,destination_ntwk_addres,
                translated_source_ntwk_addres if SNAT else None,translated_destination_ntwk_addres if DNAT else None,
                                                                               translated_dest_port if TDPort else None))

            source_address_range = list(ipaddress.ip_network(source_ntwk_addres+'/22').hosts())[3:]
            destination_address = list(ipaddress.ip_network(destination_ntwk_addres+'/22').hosts())[3:]
            translated_source_address = list(ipaddress.ip_network(translated_source_ntwk_addres+'/22').hosts())[3:]
            translated_destination_address = list(ipaddress.ip_network(translated_destination_ntwk_addres+'/22').hosts())[3:]
            for i in range(0,count):
                prio[str(priority)]= {
                    "dir": direction,
                    "enable": True,
                    "comment": "",
                    "gms_marked": False,
                    "match": {
                      "intf": lanInterfaceName+"."+str(vlanIdStart) if lanInterfaceName != "any" else "any",
                      "proto": "any",
                      "src_subnet": str(source_address_range[i])+"/32",
                      "dst_subnet": str(destination_address[i])+"/32",
                      "dst_port": dest_port+i
                    },
                    "set": {
                          "trans_src":  str(translated_source_address[i])+"/32" if SNAT else "",
                          "trans_dst": str(translated_destination_address[i])+"/32" if DNAT else "",
                          "trans_dport": translated_dest_port+i if TDPort == True else ""
                    }
                  }
                priority += 1
            vlanIdStart += 1
        nat_rule_data = {}
        # nat_rule_data['map1'] = {'prio': prio}
        out = applianceGetBySp(RestURL.NAT_SET_MAPS, sp)
        out['map1']['prio'].update(prio)
        appliancePostBySp(RestURL.NAT_SET_MAPS, out, sp)
        time.sleep(60)

    def scale_out_branch_nat_rules_for_512_rules(self, lanInterfaceName=None, vlanIdStart=None, count=None, sp=None,
                                   direction=None, TDPort=False, SNAT=False, DNAT=False,
                                   source_ntwk_address=None, translated_source_ntwk_address=None,
                                   translated_destination_ntwk_address=None, destination_ntwk_address=None,
                                   no_of_interfacs=None,dest_port=None,translated_dest_port=None):
        if dest_port is None:
            dest_port  = self.dest_port
        if translated_dest_port is None:
            translated_dest_port = self.dpat_port
        priority = 10
        prio = {}
        for i in range(no_of_interfacs):
            source_ntwk_addres = source_ntwk_address[i]
            translated_source_ntwk_addres = translated_source_ntwk_address[i]
            translated_destination_ntwk_addres = translated_destination_ntwk_address[i]
            destination_ntwk_addres = destination_ntwk_address[i]
            self.step.genStep(
                "create NAT rules on interface:%s with Network Address source_address:%s, destination_address:%s  translated_source_address:%s, "
                "translated_destination_address:%s TDPort:%s Direction:%s" % ("lan0." + str(vlanIdStart),
                                                                              source_ntwk_addres,
                                                                              destination_ntwk_addres,
                                                                              translated_source_ntwk_addres if SNAT else None,
                                                                              translated_destination_ntwk_addres if DNAT else None,
                                                                              translated_dest_port if TDPort else None,
                                                                              direction))

            source_address_range = list(ipaddress.ip_network(source_ntwk_addres + '/22').hosts())[3:]
            destination_address = list(ipaddress.ip_network(destination_ntwk_addres + '/22').hosts())[3:]
            translated_source_address = list(ipaddress.ip_network(translated_source_ntwk_addres + '/22').hosts())[3:]
            translated_destination_address = list(
                ipaddress.ip_network(translated_destination_ntwk_addres + '/22').hosts())[3:]
            for i in range(0, count):
                prio[str(priority)] = {
                    "dir": direction,
                    "enable": True,
                    "comment": "",
                    "gms_marked": False,
                    "match": {
                        "intf": lanInterfaceName + "." + str(vlanIdStart) if lanInterfaceName != "any" else "any",
                        "proto": "any",
                        "src_subnet": str(source_address_range[i]) + "/32",
                        "dst_subnet": str(destination_address[i]) + "/32",
                        "dst_port": dest_port + i
                    },
                    "set": {
                        "trans_src": str(translated_source_address[i]) + "/32" if SNAT else "",
                        "trans_dst": str(translated_destination_address[i]) + "/32" if DNAT else "",
                        "trans_dport": translated_dest_port + i if TDPort == True else ""
                    }
                }
                priority += 1
            vlanIdStart += 1
        nat_rule_data = {}
        nat_rule_data['map1'] = {'prio': prio}
        self.step.genStep("creating another 6144 rules by using differnt prioroty and port numbers with same ip address")
        dest_port=self.dest_port_start_1
        translated_dest_port = self.dpat_port_start_1
        priority=self.priority
        vlanIdStart = self.vlanIdStart
        for i in range(no_of_interfacs):
            source_ntwk_addres = source_ntwk_address[i]
            translated_source_ntwk_addres = translated_source_ntwk_address[i]
            translated_destination_ntwk_addres = translated_destination_ntwk_address[i]
            destination_ntwk_addres = destination_ntwk_address[i]
            self.step.genStep(
                "create NAT rules on interface:%s with Network Address source_address:%s, destination_address:%s  translated_source_address:%s, "
                "translated_destination_address:%s Dest Port :%s TDPort:%s Direction:%s" % ("lan0." + str(vlanIdStart),
                                                                              source_ntwk_addres,
                                                                              destination_ntwk_addres,
                                                                              translated_source_ntwk_addres if SNAT else None,
                                                                              translated_destination_ntwk_addres if DNAT else None,
                                                                              dest_port,
                                                                              translated_dest_port if TDPort else None,
                                                                              direction))

            source_address_range = list(ipaddress.ip_network(source_ntwk_addres + '/22').hosts())[3:]
            destination_address = list(ipaddress.ip_network(destination_ntwk_addres + '/22').hosts())[3:]
            translated_source_address = list(ipaddress.ip_network(translated_source_ntwk_addres + '/22').hosts())[3:]
            translated_destination_address = list(
                ipaddress.ip_network(translated_destination_ntwk_addres + '/22').hosts())[3:]
            for i in range(0, count):
                prio[str(priority)] = {
                    "dir": direction,
                    "enable": True,
                    "comment": "",
                    "gms_marked": False,
                    "match": {
                        "intf": lanInterfaceName + "." + str(vlanIdStart) if lanInterfaceName != "any" else "any",
                        "proto": "any",
                        "src_subnet": str(source_address_range[i]) + "/32",
                        "dst_subnet": str(destination_address[i]) + "/32",
                        "dst_port": dest_port + i
                    },
                    "set": {
                        "trans_src": str(translated_source_address[i]) + "/32" if SNAT else "",
                        "trans_dst": str(translated_destination_address[i]) + "/32" if DNAT else "",
                        "trans_dport": translated_dest_port + i if TDPort == True else ""
                    }
                }
                priority += 1
            vlanIdStart += 1
        nat_rule_data['map1']['prio'].update(prio)
        appliancePostBySp(RestURL.NAT_SET_MAPS, nat_rule_data, sp)
        time.sleep(240)



