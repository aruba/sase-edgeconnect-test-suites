import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
import copy

pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_acl
]
class TestSystemTestAutomationScaleAcl(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61436:
    Test Case to Verify Max number of supported ACL's(500) can be configured in appliance with Vrf and without vrf
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.vrf_count= int(os.environ["VRF_COUNT"])
        # logger.info(self.vrf_count)
        self.vrf_count = 50
        self.segments_list = ["vrf" + str(x) for x in range(1, self.vrf_count + 1)]
        self.sub_interfces = [["lan0." + str(x) for x in range(1, 26)], ["lan1." + str(x) for x in range(1, 26)],
                              ["lan2." + str(x) for x in range(1, 26)], ["lan3." + str(x) for x in range(1, 26)],
                              ["lan4." + str(x) for x in range(1, 26)], ["lan5." + str(x) for x in range(1, 4)]]
        self.tg_sub_interfces = [["eth1." + str(x) for x in range(1, 26)], ["eth1." + str(x) for x in range(26, 51)],
                                 ["eth1." + str(x) for x in range(51, 76)], ["eth1." + str(x) for x in range(76, 101)],
                                 ["eth1." + str(x) for x in range(101, 126)],
                                 ["eth1." + str(x) for x in range(126, 129)]]
        self.ecva_subnets = [(lab_credentials.get('ip_2058')), (lab_credentials.get('ip_2059'))]
        self.ecvb_subnets = [(lab_credentials.get('ip_2063')), (lab_credentials.get('ip_2064'))]
        self.wanem_subnets = [(lab_credentials.get('ip_2060')), (lab_credentials.get('ip_2062'))]
        self.zone_list = ["zone" + str(x) for x in range(1, self.vrf_count + 1)]
        self.gmsrest = GmsRest()
        self.sp1 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][0])
        self.sp1_ses = ApplianceSession(self.sp1)
        self.sp2 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][1])
        self.sp2_ses = ApplianceSession(self.sp2)
        self.spsessions = [self.sp1_ses, self.sp2_ses]
        self.sps = [self.sp1, self.sp2]
        self.sps_name = self.drive_data['appliance']
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepks = [self.netpk1, self.netpk2]
        self.tga_ses = []
        self.tgb_ses = []

        self.wanem_ses = createWanemCliSession(0)
        self.overlays1 = ["overlay" + str(x) for x in range(1, 8)]
        logger.info(self.vrf_count)
        if self.vrf_count <= 25:
            self.tg_sub_interface_list = self.tg_sub_interfces[:1]
            self.ec_sub_interface_list = self.sub_interfces[:1]
            self.tgas = self.drive_data['tga'][:1]
            self.tgbs = self.drive_data['tgb'][:1]
            self.overlays = self.overlays1[:1]
            logger.info(self.tgas)
        elif self.vrf_count <= 50:
            self.tg_sub_interface_list = self.tg_sub_interfces[:2]
            self.ec_sub_interface_list = self.sub_interfces[:2]
            self.tgas = self.drive_data['tga'][:2]
            self.tgbs = self.drive_data['tgb'][:2]
            self.overlays = self.overlays1[:2]
        elif self.vrf_count <= 75:
            self.tg_sub_interface_list = self.tg_sub_interfces[:3]
            self.ec_sub_interface_list = self.sub_interfces[:3]
            self.tgas = self.drive_data['tga'][:3]
            self.tgbs = self.drive_data['tgb'][:3]
            self.overlays = self.overlays1[:3]
        elif self.vrf_count <= 100:
            self.tg_sub_interface_list = self.tg_sub_interfces[:4]
            self.ec_sub_interface_list = self.sub_interfces[:4]
            self.tgas = self.drive_data['tga'][:4]
            self.tgbs = self.drive_data['tgb'][:4]
            self.overlays = self.overlays1[:4]
        elif self.vrf_count <= 125:
            self.tg_sub_interface_list = self.tg_sub_interfces[:5]
            self.ec_sub_interface_list = self.sub_interfces[:5]
            self.tgas = self.drive_data['tga'][:5]
            self.tgbs = self.drive_data['tgb'][:5]
            self.overlays = self.overlays1[:5]
        else:
            self.tg_sub_interface_list = self.tg_sub_interfces
            self.ec_sub_interface_list = self.sub_interfces
            self.tgas = self.drive_data['tga']
            self.tgbs = self.drive_data['tgb']
            self.overlays = self.overlays1

        for tg in self.tgas:
            ses = createSpecificTgInfos([tg])
            self.tga_ses.append(ses[0]['tgsess'])
        for tg in self.tgbs:
            ses = createSpecificTgInfos([tg])
            self.tgb_ses.append(ses[0]['tgsess'])

        self.all_src_sess = []
        self.all_dst_sess = []
        self.all_src_sess.extend(self.tga_ses)
        self.all_dst_sess.extend(self.tgb_ses)

        self.ecva_sub_ip = self.get_usable_ip_list(self.ecva_subnets)
        self.ecvb_sub_ip = self.get_usable_ip_list(self.ecvb_subnets)
        self.wanem_sub_ip = self.get_usable_ip_list(self.wanem_subnets)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_deployment.json") as f:
            data = f.read()
        self.eca_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_deployment.json") as f:
            data = f.read()
        self.ecb_dep_data = json.loads(data)
        self.vrf_id_list = {}
        self.vrf_zone_id = {}
        self.spsessions2 = [ApplianceSession(x) for x in self.sps]
        self.beyond900 = compareApplianceVersion(self.spsessions2[0], '9.0.0')


    def test_500_acl(self):
        self.step.genInfo("Test case to verify adding and deletion of 500 ACL entries(5 acl's * 100) without segments")
        prio=150
        tcp_port=500
        self.appliance_acl = ["ApplianceAcl" + str(x) for x in range(1,8)]
        for cnt,ovrly in enumerate(self.overlays1[:5]):
            self.createBIO_vrf_scale(name=ovrly, acl_type=self.appliance_acl[cnt])
        for ovrl in self.overlays1[:5]:
            self.applyBIO(BIO=ovrl,sps=self.sps)
        self.step.genStep("Adding 500 ACL entries without segments")
        data={"data":{},"options":{"merge":False,"delDependent":True}}
        overlay_id = self.get_overlay_id(self.overlays[0])
        #logger.info(str(overlay_id))
        for i in range(1,6):
            data["data"]["ApplianceAcl"+str(i)]={"entry":{}}
            for itm in range(99):
                data["data"]["ApplianceAcl"+str(i)]["entry"][str(prio)] = {"comment": "", "gms_marked": False, "permit": True,
                                                                 "src_ip": self.tb_params['TG1_DPIP']+"/24",
                                                                 "dst_ip": self.tb_params['TG7_DPIP']+"/24",
                                                                 "protocol":"tcp",
                                                                 "vlan": "lan0", "src_port": str(tcp_port),
                                                                 "dst_port": str(tcp_port+1000)}
                tcp_port=tcp_port+1
                prio=prio+1
        #self.step.genInfo(data)
        self.step.genStep("Add Acl entries in appliance A")
        appliancePostBySp(tail_url="acls", data=data, sp=self.sps[0])
        self.step.genStep("Add Acl entries in appliance B")
        appliancePostBySp(tail_url="acls", data=data, sp=self.sps[1])
        prio=150
        tcp_port=500
        pointer=0
        for i in range(1, 6):
            for traffic in range(99):
                self.send_ping_or_tcp_or_udp(src_ip=self.tb_params['TG1_DPIP'], dst_ip=self.tb_params['TG7_DPIP'],
                                             tga=self.tga_ses[0], tgb=self.tgb_ses[0], proto="tcp",
                                             dst_port=str(tcp_port+1000),
                                             src_port=str(tcp_port))
                # self.step.genInfo("Verifying Flows in appliance A")
                out = self.GetFlowWithVrfId1(self.nepks[0], src=self.tb_params['TG1_DPIP'],
                                             dst=self.tb_params['TG7_DPIP'], protocol="tcp", port1=str(tcp_port),
                                             port2=str(tcp_port+1000))
                logger.info(out)
                flow=[x for x in out if "General" in x][0]["General"]["Route"]
                logger.info(flow)
                flow1=[x for x in flow if "Priority in Map (ACL)" in x]
                logger.info(flow1)
                match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                assert_true(str(prio) in match_acl[0]["Priority in Map (ACL)"])


                pointer=pointer+2
                tcp_port = tcp_port + 1
                prio = prio + 1







    # def test_systest_scale_acl(self):
    #     #self.step.genInfo("Test case to verify adding and deletion of 500 ACL entries(5 acl's * 100) with vrf segments !")
    #     self.appliance_acl=["ApplianceAcl"+str(x) for x in range(7)]
    #     #self.step.genInfo("Configure routes in TGA")
    #     self.config_intra_tg_routes(self.tg_sub_interface_list,self.ecva_sub_ip,self.ecvb_sub_ip,self.tga_ses)
    #     #self.step.genInfo("Configure routes in TGB")
    #     self.config_intra_tg_routes(self.tg_sub_interface_list, self.ecvb_sub_ip,self.ecva_sub_ip, self.tgb_ses)
    #     #self.step.genInfo("Configure deployment page of ecva with vlan interface and vrf's")
    #     self.config_sp_subint(self.ec_sub_interface_list,self.ecva_sub_ip, self.sp1)
    #     #self.step.genInfo("Configure deployment page of ecvb with vlan interface and vrf's")
    #     self.config_sp_subint(self.ec_sub_interface_list,self.ecvb_sub_ip,self.sp2)
    #     self.vrf_id_list = self.get_all_segment_id()
    #     #self.step.genInfo("Configure ACL entries in ecva")
    #     self.config_acl(5000, 6000, 2000, 3000,self.sps[0])
    #     #self.step.genInfo("Configure ACL entries in ecvb")
    #     self.config_acl(6000, 5000, 3000, 2000,self.sps[1])
    #     for cnt,bio in enumerate(self.overlays):
    #         self.createBIO_vrf_scale(name=bio,acl_type=self.appliance_acl[cnt])
    #     time.sleep(30)
    #     self.gmsrest.addApplyOverlays()
    #     time.sleep(90)
    #     #self.step.genInfo("send ping,tcp and udp traffic and verify flows")
    #     self.send_traffic_verify_acl()
        # for i in self.appliance_acl:
        #     url="acls/"+i
        #     #self.step.genInfo("Delete Acl in ecva :"+i)
        #     applianceRestDeleteBySp(url,self.sp1)
        #     #self.step.genInfo("Delete Acl in ecvb :" + i)
        #     applianceRestDeleteBySp(url,self.sp2)


    def config_acl(self,src_tcp,dst_tcp,src_udp,dst_udp,sp):
        #self.step.genInfo("configuring acl entries with tcp_client port start range:"+str(src_tcp)+"tcp_server start range:"+str(dst_tcp))
        #self.step.genInfo("configuring acl entries with udp_client port start range:" + str(src_udp) + "udp_server start range:" + str(dst_udp))
        data = {"data": {}, "options": {"merge": False, "delDependent": True}}
        vlan=1
        itr=1
        pointer=0
        prio=110
        for count1,i in enumerate(self.sub_interfces):
            data["data"][self.appliance_acl[count1]] = {"entry": {}}
            for count2,itm in enumerate(i):
                if vlan <=100 and vlan<=self.vrf_count*3:
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio)] = {"comment": "", "gms_marked": False, "permit": True,
                                                                     "src_ip": self.ecva_sub_ip[pointer]+"/30",
                                                                     "dst_ip": self.ecvb_sub_ip[pointer]+"/30",
                                                                     "protocol":"tcp",
                                                                     "vlan": itm[:5]+str(itr), "src_port": str(src_tcp),
                                                                     "dst_port": str(dst_tcp)}
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio+1)] = {"comment": "", "gms_marked": False, "permit": True,
                                                                     "src_ip": self.ecva_sub_ip[pointer]+"/30",
                                                                     "dst_ip": self.ecvb_sub_ip[pointer]+"/30",
                                                                     "protocol": "udp",
                                                                     "vlan": itm[:5]+str(itr), "src_port": str(src_udp),
                                                                     "dst_port": str(dst_udp)}
                    data["data"][self.appliance_acl[count1]]["entry"][str(prio+2)] = {"comment": "", "gms_marked": False, "permit": True,
                                                                     "src_ip": self.ecva_sub_ip[pointer]+"/30",
                                                                     "dst_ip": self.ecvb_sub_ip[pointer]+"/30",
                                                                     "protocol": "icmp",
                                                                     "vlan": itm[:5]+str(itr)}
                    vlan = vlan + 3
                    pointer = pointer + 2
                    src_udp=src_udp+1
                    src_tcp=src_tcp+1
                    dst_tcp=dst_tcp+1
                    dst_udp=dst_udp+1
                    prio=prio+3
                    itr=itr+1
                else:
                    continue
        #self.step.genInfo(data)
        appliancePostBySp(tail_url="acls", data=data, sp=sp)


    def send_traffic_verify_acl(self):
        src_udp=2000
        dst_udp=3000
        src_tcp=5000
        dst_tcp=6000
        vlan=1
        pointer=0
        prio=110
        for count1,i in enumerate(self.sub_interfces):
            for count2,itm in enumerate(i):
                if vlan<=self.vrf_count:
                    #self.step.genInfo("Sending tcp,udp and ping traffic from tga to tgb")

                    self.send_ping_or_tcp_or_udp(src_ip=self.ecva_sub_ip[pointer], dst_ip=self.ecvb_sub_ip[pointer],
                                                 tga=self.tga_ses[count1], tgb=self.tgb_ses[count1], proto="tcp", dst_port=str(dst_tcp),
                                                 src_port=str(src_tcp))
                    self.send_ping_or_tcp_or_udp(src_ip=self.ecva_sub_ip[pointer], dst_ip=self.ecvb_sub_ip[pointer],
                                                 tga=self.tga_ses[count1], tgb=self.tgb_ses[count1], proto="udp", dst_port=str(dst_udp),
                                                 src_port=str(src_udp))
                    self.send_ping_or_tcp_or_udp(dst_ip=self.ecvb_sub_ip[pointer], tga=self.tga_ses[count1],
                                                 proto="icmp")
                    #self.step.genInfo("Verifying Flows in appliance A")
                    out=self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="tcp",port1=str(src_tcp),port2=str(dst_tcp))
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    #self.step.genInfo(match_acl)
                    #self.step.genInfo("Verifying "+str(prio)+" in Priority in Map (ACL)")
                    assert_true(str(prio) in match_acl[0]["Priority in Map (ACL)"])
                    out=self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="udp",port1=str(src_udp),port2=str(dst_udp))
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    #self.step.genInfo("Verifying " + str(prio+1) + " in Priority in Map (ACL)")
                    assert_true(str(prio+1) in match_acl[0]["Priority in Map (ACL)"])
                    out=self.GetFlowWithVrfId1(self.nepks[0], src=self.ecva_sub_ip[pointer], dst=self.ecvb_sub_ip[pointer], protocol="icmp")
                    match_acl = [x for x in [x for x in out if "General" in x][0]["General"]["Route"] if "Priority in Map (ACL)" in x]
                    #self.step.genInfo("Verifying " + str(prio + 2) + " in Priority in Map (ACL)")
                    assert_true(str(prio+2) in match_acl[0]["Priority in Map (ACL)"])
                    vlan = vlan + 1
                    pointer = pointer + 2
                    src_udp=src_udp+1
                    src_tcp=src_tcp+1
                    dst_tcp=dst_tcp+1
                    dst_udp=dst_udp+1
                    prio = prio + 3

                else:
                    continue

    def config_sp_subint(self,sub_interfces,ecv_sub_ip,sp):
        self.step.genStep("Configuring Vlan interfaces in EC deployment page")
        self.output = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        pointer = 1
        vlan = 1
        for j in sub_interfces:
            for rtr,i in enumerate(self.output["modeIfs"]):
                    for count,itm in enumerate(range(len(j))):
                        if vlan <= self.vrf_count and j[0][:4] == i['ifName']:
                            new={'comment': '', 'harden': 0, 'zone': 0, 'maxBW': {}, 'wanNexthop': ('0.0.0.0'), 'ip': ecv_sub_ip[pointer], 'mask': 30, 'lanSide': True, 'wanSide': False, 'vrf': 0, 'behindNAT': 'none', 'dhcp': False,'label': '','vlan':vlan}
                            self.output["modeIfs"][rtr]["applianceIPs"].append(new)
                            vlan = vlan + 1
                            pointer = pointer + 2
                        else:
                            continue
        #self.step.genInfo(self.output)
        appliancePostBySp(RestURL.DEPLOYMENT, self.output,sp)
        self.output1 = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        #self.step.genInfo("data after deployment page update")
        #self.step.genInfo(self.output1)

    def tearDown(self):
        try:
            self.step.genStep("TearDown started")
            self.step.genStep("Abort traffic in tg's")
            for tg in self.tga_ses:
                self.ping_iperf_abort(src_tg=tg)
            for tg in self.tgb_ses:
                self.ping_iperf_abort(src_tg=tg)
            self.step.genStep("Delete vlan interfaces in tg's")
            self.config_tg_int(self.tg_sub_interface_list, self.ecva_sub_ip,self.tga_ses, action="del")
            self.config_tg_int(self.tg_sub_interface_list, self.ecvb_sub_ip,self.tgb_ses, action="del")
            self.step.genStep("Reset flows in appliances")
            self.spsessions[0].execute("active-flows reset-all")
            self.spsessions[1].execute("active-flows reset-all")
            self.delete_vrf_segments()
            self.disable_vrf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.del_acl()
            self.step.genStep("Restore Deployment page configuration in EC")
            appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data, self.sp1)
            appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sp2)
            self.reboot_appliances()
            self.step.genStep("Close all sessions")
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

