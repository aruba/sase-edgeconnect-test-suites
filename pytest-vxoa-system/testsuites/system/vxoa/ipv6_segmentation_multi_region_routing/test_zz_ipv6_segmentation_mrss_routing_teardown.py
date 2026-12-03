import pytest
import os,sys
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *


pytestmark = [pytest.mark.ipv6_segmentation_mrss_routing,pytest.mark.test_zz_ipv6_segmentation_mrss_routing_teardown]
class testzzipv6segmentationmrssroutingteardown(SystemVxoaIpv6SegmentationMrssTemp,TestCase):
    """
    Ipv6 Segmentation Mrss teardown
    Description:cleanup ipv6 segmentation,HA,Hub and spoke ,region configs
    Supported Version: <redacted-ip>+
    Category/group:routing
    Feature:ipv6 segmentation
    author: shankar

    steps:
        1. Delete overlay
        2. Delete firewall zone security policies
        3. Delete segmentations
        4. Delete Regions and static route configurations
        5. Restore Deployment page of all EC's

    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO23-TGA1", "SQA-AUTO23-TGA3","SQA-AUTO23-TGB1","SQA-AUTO23-TGC2","SQA-AUTO23-TGC3","SQA-AUTO23-TGD1"]
        self.sp_names = ["SQA-AUTO23-ECVA", "SQA-AUTO23-ECVB","SQA-AUTO23-ECVC","SQA-AUTO23-ECVD","SQA-AUTO23-ECVF","SQA-AUTO23-ECVE"]
        self.vr_names = ["SQA-AUTO23-VR1","SQA-AUTO23-VR2"]
        self.default_vrf="Default"
        self.segments=self.drive_data['all_segments']
        self.zone=self.drive_data['all_zones']
        self.wan_interface=["wan0","wan1","wan2"]
        self.lan_interface=["lan0","lan2"]
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.overlay_name="ipv6_segment"
        self.traffic_type = "ping"
        self.ip_type = 'ipv6'
        self.regions = ["Region-A", "Region-B"]
        self.static_routes = self.drive_data['static_routes']
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecva_dep.json") as f:
            data = f.read()
        self.eca_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvb_dep.json") as f:
            data = f.read()
        self.ecb_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvc_dep.json") as f:
            data = f.read()
        self.ecc_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvd_dep.json") as f:
            data = f.read()
        self.ecd_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecve_dep.json") as f:
            data = f.read()
        self.ece_dep_data = json.loads(data)
        with open(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/ecvf_dep.json") as f:
            data = f.read()
        self.ecf_dep_data = json.loads(data)


    def test_zz_ipv6_segmentation_mrss_routing_teardown(self):
        self.step.genStep("Delete Overlay")
        self.delete_ipsla_vrrp_monitor(self.sps[1])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        # self.deleteIntersegment_DNAT(segment=self.segments[1])
        # self.deleteIntersegment_DNAT(segment="Default")
        self.step.genStep("Delete security maps")
        for i in self.sps:
            self.delete_security_map(i)
        self.step.genStep("Delete segments")
        self.delete_segments()
        self.disable_vrf()
        self.step.genStep("Delete HA config")
        postGmsRestSession(GmsRestURL.HAGROUPS, {})
        time.sleep(60)
        self.step.genStep("Delete Regions")
        self.unassignRegions()
        self.removeRegions()
        self.unconfigHub(nepks=self.nepks)
        self.step.genStep("Delete static routes")
        self.delStaticRoutes()
        clearAllVRInfo(self.vrs)
        self.step.genStep("Restore all settings.")
        if len(self.tgs) > 0:
            for tgs in self.tgs:
                tgs["tgsess"].execute("killall ping")
                tgs["tgsess"].execute("killall iperf")

    def tearDown(self):
        self.spsessions[2].execute("no interface wan0 shutdown")
        self.spsessions[2].execute("no interface wan1 shutdown")
        self.delete_ipsla_vrrp_monitor(self.sps[0])
        self.delete_ipsla_vrrp_monitor(self.sps[1])
        self.step.genStep("Restore Deployment page configuration in EC")
        appliancePostBySp(RestURL.DEPLOYMENT, self.eca_dep_data,self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecb_dep_data, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecc_dep_data, self.sps[2])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecd_dep_data, self.sps[3])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ecf_dep_data, self.sps[4])
        appliancePostBySp(RestURL.DEPLOYMENT, self.ece_dep_data, self.sps[5])
        clearAllTgInfos(self.tgs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()

