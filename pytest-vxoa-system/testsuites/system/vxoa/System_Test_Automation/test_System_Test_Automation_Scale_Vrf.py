import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *


pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_automation_scale_vrf
]
class TestSystemTestAutomationScaleVrf(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-61438: GMS-19691
    Test case to scale max supported vrf segments (127 ) and verify intra vrf flows between tg's
    """

    def init(self):
        #self.vrf_count = 10
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrf_count= int(os.environ["VRF_COUNT"])
        #logger.info(self.vrf_count)
        #self.vrf_count = 10
        self.segments_list=["vrf"+str(x) for x in range(1,self.vrf_count+1)]
        self.sub_interfces=[["lan0."+str(x) for x in range(1,26)],["lan1."+str(x) for x in range(1,26)],["lan2."+str(x) for x in range(1,26)],["lan3."+str(x) for x in range(1,26)],["lan4."+str(x) for x in range(1,26)],["lan5."+str(x) for x in range(1,4)]]
        self.tg_sub_interfces = [["eth1." + str(x) for x in range(1, 26)], ["eth1." + str(x) for x in range(26, 51)],
                            ["eth1." + str(x) for x in range(51, 76)], ["eth1." + str(x) for x in range(76, 101)],
                            ["eth1." + str(x) for x in range(101, 126)], ["eth1." + str(x) for x in range(126, 129)]]
        self.ecva_subnets=[(lab_credentials.get('ip_2058')),(lab_credentials.get('ip_2059'))]
        self.ecvb_subnets=[(lab_credentials.get('ip_2063')),(lab_credentials.get('ip_2064'))]
        self.wanem_subnets = [(lab_credentials.get('ip_2060')), (lab_credentials.get('ip_2062'))]
        self.zone_list = ["zone" + str(x) for x in range(1, self.vrf_count + 1)]
        self.gmsrest= GmsRest()
        self.sps_name = self.drive_data['appliance']
        self.sp1 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][0])
        self.sp1_ses=ApplianceSession(self.sp1)
        self.sp2 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][1])
        self.sp2_ses = ApplianceSession(self.sp2)
        self.spsessions=[self.sp1_ses,self.sp2_ses]
        self.sps=[self.sp1,self.sp2]
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepks=[self.netpk1,self.netpk2]
        self.tga_ses = []
        self.tgb_ses=[]

        self.wanem_ses=createWanemCliSession(0)
        self.overlays1=["overlay"+str(x) for x in range(1,8)]
        logger.info(self.vrf_count)
        if self.vrf_count<=25:
            self.tg_sub_interface_list=self.tg_sub_interfces[:1]
            self.ec_sub_interface_list=self.sub_interfces[:1]
            self.tgas=self.drive_data['tga'][:1]
            self.tgbs = self.drive_data['tgb'][:1]
            self.overlays=self.overlays1[:1]
            logger.info(self.tgas)
        elif self.vrf_count<=50:
            self.tg_sub_interface_list=self.tg_sub_interfces[:2]
            self.ec_sub_interface_list=self.sub_interfces[:2]
            self.tgas=self.drive_data['tga'][:2]
            self.tgbs = self.drive_data['tgb'][:2]
            self.overlays = self.overlays1[:2]
        elif self.vrf_count <=75:
            self.tg_sub_interface_list=self.tg_sub_interfces[:3]
            self.ec_sub_interface_list=self.sub_interfces[:3]
            self.tgas=self.drive_data['tga'][:3]
            self.tgbs = self.drive_data['tgb'][:3]
            self.overlays = self.overlays1[:3]
        elif self.vrf_count<=100:
            self.tg_sub_interface_list=self.tg_sub_interfces[:4]
            self.ec_sub_interface_list=self.sub_interfces[:4]
            self.tgas=self.drive_data['tga'][:4]
            self.tgbs = self.drive_data['tgb'][:4]
            self.overlays = self.overlays1[:4]
        elif self.vrf_count<=125:
            self.tg_sub_interface_list=self.tg_sub_interfces[:5]
            self.ec_sub_interface_list=self.sub_interfces[:5]
            self.tgas=self.drive_data['tga'][:5]
            self.tgbs = self.drive_data['tgb'][:5]
            self.overlays = self.overlays1[:5]
        else:
            self.tg_sub_interface_list=self.tg_sub_interfces
            self.ec_sub_interface_list=self.sub_interfces
            self.tgas=self.drive_data['tga']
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
        self.wanem_sub_ip=self.get_usable_ip_list(self.wanem_subnets)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_deployment.json") as f:
            data=f.read()
        self.eca_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_deployment.json") as f:
            data=f.read()
        self.ecb_dep_data= json.loads(data)
        self.vrf_id_list = {}
        self.vrf_zone_id={}
        self.spsessions2 = [ApplianceSession(x) for x in self.sps]
        self.beyond900 = compareApplianceVersion(self.spsessions2[0], '9.0.0')
        self.init()

    def test_systest_scale_vrf(self):
        self.step.genStep("Test case to configure max supported vrf's")
        self.enable_vrf()
        self.add_segments(self.segments_list)
        time.sleep(120)
        self.vrf_id_list = self.get_all_segment_id()
        self.vrf_zone_id=self.get_zone_id_vrf()
        configured_id=self.get_app_seg_list(self.spsessions[0])
        self.step.genStep("Verify segments are pushedd to appliances")
        assert_equal(configured_id,self.vrf_count+1)
        self.enableSubnetSharing_vrf(sps=self.sps)
        time.sleep(60)
        self.step.genStep("Configuring TG vlan interface and static routes")
        self.config_intra_tg_routes(self.tg_sub_interface_list,self.ecva_sub_ip,self.ecvb_sub_ip,self.tga_ses)
        self.config_intra_tg_routes(self.tg_sub_interface_list, self.ecvb_sub_ip,self.ecva_sub_ip, self.tgb_ses)
        self.step.genStep("Configuring vlan interface and vrf's in deployment page")
        self.config_sp_vrf(self.ec_sub_interface_list,self.ecva_sub_ip, self.sp1)
        self.config_sp_vrf(self.ec_sub_interface_list,self.ecvb_sub_ip,self.sp2)
        time.sleep(10)
        self.createBIO_vrf_scale(name=self.overlays[0])
        self.applyBIO(BIO=self.overlays[0],sps=self.sps)
        self.step.genStep("Send ping and verify intra vrf communication")
        self.send_ping_intra_vrf(self.tg_sub_interface_list,self.ecvb_sub_ip,self.tga_ses)
        time.sleep(50)
        self.verify_scaled_flows(self.nepks[1], self.vrf_count, self.ecva_sub_ip, self.ecvb_sub_ip, "icmp")


    def config_sp_vrf(self,sub_interfces,ecv_sub_ip,sp):
        self.step.genStep("Started vlan int and vrf config on ec's")
        self.output = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        pointer = 1
        vlan = 1
        for j in sub_interfces:
            for rtr,i in enumerate(self.output["modeIfs"]):
                    for count,itm in enumerate(range(len(j))):
                        if vlan <= self.vrf_count and j[0][:4] == i['ifName']:
                            #logger.info(int(self.vrf_id_list["vrf" + str(vlan)]))
                            zone_id=self.vrf_zone_id[str(self.vrf_id_list["vrf"+str(vlan)])]["0"]["id"]
                            #logger.info(self.vrf_zone_id[str(self.vrf_id_list["vrf"+str(vlan)])]["0"]["id"])
                            new={'comment': '', 'harden': 0, 'zone': zone_id, 'maxBW': {}, 'wanNexthop': ('0.0.0.0'), 'ip': ecv_sub_ip[pointer], 'mask': 30, 'lanSide': True, 'wanSide': False, 'vrf': int(self.vrf_id_list["vrf"+str(vlan)]), 'behindNAT': 'none', 'dhcp': False,'label': '','vlan':vlan}
                            self.output["modeIfs"][rtr]["applianceIPs"].append(new)
                            vlan = vlan + 1
                            pointer = pointer + 2
                        else:
                            continue
        #self.step.genInfo(self.output)
        appliancePostBySp(RestURL.DEPLOYMENT, self.output,sp)
        self.output1 = applianceGetBySp(RestURL.DEPLOYMENT,sp)
        #self.step.genInfo("Deployment Data after vrf config")
        #self.step.genInfo(self.output1)


    def send_ping_intra_vrf(self,tg_sub_interfaces,ecvb_sub_ip,tgs):
        self.step.genStep("initiate ping request to tgb's")
        pointer = 0
        vlan = 1
        for count, i in enumerate(tg_sub_interfaces):
            for j in i:
                if vlan <= self.vrf_count:
                    cmd="ping %s &"%(ecvb_sub_ip[pointer])
                    #self.step.genInfo(cmd)
                    tgs[count].execute(cmd)
                    pointer = pointer + 2
                    vlan = vlan + 1

    def verify_scaled_flows(self,netpk,flow_count,ecva_sub_ip,ecvb_sub_ip,proto):
        pointer = 0
        for count, i in enumerate(range(1,flow_count)):
            cmd="verifying flow of src %s and dst %s and protocol %s"%(str(ecva_sub_ip[pointer]), str(ecvb_sub_ip[pointer]), proto)
            #self.step.genInfo(cmd)
            output=self.GetFlowWithVrfId1(netpk,src=ecva_sub_ip[pointer],dst=ecvb_sub_ip[pointer],protocol=proto,uptime="anytime")
            match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Source Segment" in x]
            #self.step.genInfo("Expected:"+"vrf"+str(i)+" Actual:"+match_acl[0]["Source Segment"])
            assert_true("vrf"+str(i) in match_acl[0]["Source Segment"])
            match_acl = [x for x in [x for x in output if "General" in x][0]["General"]["Segments"] if "Dest Segment" in x]
            #self.step.genInfo("Expected:" + "vrf" + str(i) + " Actual:" + match_acl[0]["Dest Segment"])
            assert_true("vrf"+str(i) in match_acl[0]["Dest Segment"])
            pointer=pointer+2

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
            self.after()
            self.step.genStep("Close all sessions")
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            self.reboot_appliances()
            list(map(lambda x: x.close(), self.spsessions))
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
