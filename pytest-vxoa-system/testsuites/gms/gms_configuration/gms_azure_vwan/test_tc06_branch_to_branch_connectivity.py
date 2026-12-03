import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc6_azure_Branch_To_Branch_Connectivity
]
class TestBranchToBranchConnectivity(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56470: Verify branch to branch icmp,tcp and udp traffic and validate flow contains thirdparty tunnel info on wan routing interface
        author: srajappa
        """

        def set_non_default_seg(self):
            self.vmip = self.getAzureVmInterfaceIp()
            self.seg_id = self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
            self.add_dnat_rule(self.vmip,self.seg_id)
            self.add_security_policies(self.seg_id)
            data={str(self.seg_id)+"_0": {"enable": False,"gms_marked": True,"comment": ""}}
            postGmsRestSession(tail_url="vrf/config/snatMaps", post_data=data)
            self.spsessions[0].execute('subnet %s' % self.tg1_eth1_ip+"/32")
            self.spsessions[1].execute('subnet %s' % self.tg2_eth1_ip+"/32")
            time.sleep(60)

        def add_security_policies(self,seg_id):
            data = {}
            data["data"] = {}
            data["settings"] = {"map1": {"logging": {"imp_fw_drop": "2"}}}
            data["option"] = {"merge": False, "templateApply": False}
            zone_id1=self.get_zone_id_vrf()
            zone_id=zone_id1[str(seg_id)]["0"]["id"]
            dict={}
            dict[str(zone_id) + "_" + "0"] = {'prio': {
                '65535': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'},
                          'set': {'action': 'deny'}, 'gms_marked': True, 'match': {}},
                '20000': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'},
                          'set': {'action': 'allow'}, 'gms_marked': True, 'match': {}}}}
            data["data"]["map1"] = dict
            postGmsRestSession(tail_url="vrf/config/securityPolicies?map=" + str(seg_id) + "_0", post_data=data)
            dict = {}
            dict["0" + "_" + str(zone_id)] = {'prio': {
                '65535': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'},
                          'set': {'action': 'deny'}, 'gms_marked': True, 'match': {}},
                '20000': {'comment': '', 'misc': {'logging_priority': 0, 'logging': 'disable', 'rule': 'enable'},
                          'set': {'action': 'allow'}, 'gms_marked': True, 'match': {}}}}
            data["data"]["map1"] = dict
            postGmsRestSession(tail_url="vrf/config/securityPolicies?map=" + "0_"+ str(seg_id) , post_data=data)


        def test_Verify_sp_to_sp_icmp(self):
            if self.beyond9010:
                self.set_non_default_seg()
            time.sleep(30)
            self.step.genStep("change admin distance in appliance")
            for sp in self.sps:
                self.output = self.ChangeAdminDistance(sp=sp, sub_shared=40, sub_shared_bgp=40, sub_shared_ospf=40)
                #logger.info(self.output)
            time.sleep(60)
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            self.step.genStep("ping test branch to branch connectivity")
            self.SendPing(self.tgs[0]['tgsess'], self.tg2_eth1_ip)
            time.sleep(15)
            self.step.genStep("verify flow has thirdparty tunnel information in gms")
            self.flow = self.GetFlowWithSequenceId(self.netpk1, src=self.tg1_eth1_ip, dst=self.tg2_eth1_ip,protocol="icmp",key="WAN routing",val="ThirdParty_Azure")
            self.assertTrue(self.flow)

            pingAbort(src_tg=self.tgs2[0])
            pingAbort(src_tg=self.tgs[0])
            self.delete_vrf()

        def test_Verify_sp_to_sp_tcp(self):
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            self.step.genStep("iperf test branch to branch tcp connectivity")
            self.client_output=self.SendIperf(server=self.tgs2[0]['tgsess'],client=self.tgs[0]['tgsess'],server_ip=self.tg2_eth1_ip,protocol="tcp",port="5248")
            #logger.info(self.client_output)
            time.sleep(15)
            self.step.genStep("verify flow has thirdparty tunnel information in gms")
            self.flow = self.GetFlowWithSequenceId(self.netpk1, src=self.tg1_eth1_ip, dst=self.tg2_eth1_ip,
                                                   protocol="tcp", key="WAN routing", val="ThirdParty_Azure",port="5248")
            self.assertTrue(self.flow)
            # self.flow = self.GetFlowWithSequenceId(self.netpk1, src=self.tg1_eth1_ip, dst=self.tg2_eth1_ip,
            #                                            protocol="tcp", key="WAN routing", val=self.overlay,port="5248")
            # self.assertTrue(self.flow)
            self.abortSendTrafficsByIperf(server_tg_infos=self.tgs2[0], client_tg_infos=self.tgs[0])

        def test_Verify_sp_to_sp_udp(self):
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            self.step.genStep("iperf test branch to branch udp connectivity")
            self.client_output=self.SendIperf(server=self.tgs2[0]['tgsess'],client=self.tgs[0]['tgsess'],server_ip=self.tg2_eth1_ip,protocol="udp",port="5248")
            time.sleep(15)
            #logger.info(self.client_output)
            self.step.genStep("verify flow has thirdparty tunnel information in gms")
            self.flow = self.GetFlowWithSequenceId(self.netpk1, src=self.tg1_eth1_ip, dst=self.tg2_eth1_ip,
                                                   protocol="udp", key="WAN routing", val="ThirdParty_Azure",port="5248")
            self.assertTrue(self.flow)
            self.abortSendTrafficsByIperf(server_tg_infos=self.tgs2[0], client_tg_infos=self.tgs[0])

        def add_dnat_rule(self,vm_ip,dst_seg):
            data={}
            data[str(20000)]= {"match": {"acl": "", "matchstr": {"dst_ip": vm_ip+"/32"}},
                                      "set": {"dst_vrf": 0, "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
            tgb_net=".".join(self.tg2_eth1_ip.split(".")[:3]) + ".0/24"
            data[str(20001)]= {"match": {"acl": "", "matchstr": {"dst_ip":self.tg1_eth1_ip+"/32"}},
                                      "set": {"dst_vrf": 0, "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
            tgb_net1=".".join(self.tg1_eth1_ip.split(".")[:3]) + ".0/24"
            data[str(20002)]= {"match": {"acl": "", "matchstr": {"dst_ip": self.tg2_eth1_ip+"/32"}},
                                      "set": {"dst_vrf": 0, "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
            #logger.info(data)
            postGmsRestSession(tail_url="vrf/config/maps?srcSegmentId="+str(self.seg_id), post_data=data)

            data = {}
            data[str(20003)]= {"match": {"acl": "", "matchstr": {"dst_ip": self.tg1_eth1_ip+"/32"}},
                                      "set": {"dst_vrf": int(dst_seg), "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
            data[str(20004)]= {"match": {"acl": "", "matchstr": {"dst_ip": self.tg2_eth1_ip+"/32"}},
                                      "set": {"dst_vrf": int(dst_seg), "trans_dst_ip": ""}, "comment": "", "enable": True,
                                      "gms_marked": True, "misc": ""}
            postGmsRestSession(tail_url="vrf/config/maps?srcSegmentId=" + str(0), post_data=data)


        def get_zone_id_vrf(self):
            self.step.genStep("Fetching All vrf zone id's")
            vrf_zone_map = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            ##self.step.genInfo(vrf_zone_map)
            return vrf_zone_map


        def test_Verify_sp_to_sp_tcp_5min_duration(self):
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            self.step.genStep("iperf test branch to branch tcp connectivity")
            logger.info("30 flows takes 5 min to send and verify in script")
            port=5248
            for i in range(30):
                self.client_output=self.SendIperf(server=self.tgs2[0]['tgsess'],client=self.tgs[0]['tgsess'],server_ip=self.tg2_eth1_ip,protocol="tcp",port=str(port+i))

            for i in range(30):
                self.flow = self.GetFlowWithSequenceId(self.netpk1, src=self.tg1_eth1_ip, dst=self.tg2_eth1_ip,
                                                   protocol="tcp", key="WAN routing", val="ThirdParty_Azure",port=str(port+i))
                self.assertTrue(self.flow)


            self.abortSendTrafficsByIperf(server_tg_infos=self.tgs2[0], client_tg_infos=self.tgs[0])


        def delete_vrf(self):
            if self.beyond9010:
                self.spsessions[0].execute('subnet %s' % self.tg1_eth1_ip+"/32")
                self.spsessions[1].execute('subnet %s' % self.tg2_eth1_ip+"/32")
                self.seg_id = self.get_segment_id(segment="Default")
                self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
                self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
                time.sleep(20)
                self.delete_vrf_segments()
                self.disable_vrf()
                time.sleep(200)



