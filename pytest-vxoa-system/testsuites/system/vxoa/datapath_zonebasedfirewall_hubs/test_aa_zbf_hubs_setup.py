import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_aa_zbf_hubs_setup
]
class TestZBFHubsSetup(SystemVxoaFWZHubsTemp,SystemVxoaTemp,TestCase):
    """
    Setup for Zone Based Firewall Hub cases: enable overlay manager, auto subnet, add zones, overlays, security policies.
    author: ytan
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.zones = self.drive_data['zones']
        self.overlay_name = self.drive_data['overlays'][0]
        self.acl_name = self.drive_data['acls'][0]
        self.step.genStep("Disabling the New Firewall Zoning")
        self.data = {
            "enable": False
        }
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, self.data)
        self.indexes = ['a', 'b', 'c']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.indexes]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.d_ne = [x for x in appliances if x['hostName'].endswith('d')][0]['id']
        #self.clean()
        self.create_label(type="wan", name="MPLS")
        self.create_label(type="wan", name="Internet")
        self.create_label(type="wan", name="MPLS1")
        self.create_label(type="wan", name="INET1")
        self.create_label(type="lan", name="Data")
        self.create_label(type="lan", name="Voice")
        for sp in self.sps:
            self._add_Lan_WAN_label(interface="wan0",sp=sp,lable="MPLS",type="wan")
            self._add_Lan_WAN_label(interface="wan1", sp=sp, lable="Internet", type="wan")
        self.gmsrest.delOverlays()
        for sess in self.spsessions:
            configSubnetsSharing(sess, status="enable")
            configLocalSubnetsSharing(sess, status="enable", side='both')
        self.gmsrest.renameInterfaceLabels()

    def clean(self):
        try:
            self.indexes = ['a', 'b', 'c', 'd']
            self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.indexes]
            #self.wanemsession.execute("ip route del %s/32 via %s dev eth1" % (self.tb_para["tgc1-eth1"], self.tb_para["vxa-wan1-ip"]))
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            # if len(self.apply_overlays) > 0:
            #     self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep("remove hub config")
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.a_ne, post_data={"id": self.a_ne, "networkRole": 0})
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.c_ne, post_data={"id": self.c_ne, "networkRole": 0})
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.d_ne, post_data={"id": self.d_ne, "networkRole": 0})
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.b_ne, post_data={"id": self.b_ne, "networkRole": 0})
            for sp in self.sps:
                url = "acls/"
                acls=applianceGetBySp(url,sp)
                for key,val in list(acls.items()):
                    url = "acls/" + key
                    self.step.genInfo("Delete Acl in aplliances")
                    applianceRestDeleteBySp(url, sp)
            postGmsRestSession(GmsRestURL.ZONES, {})
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


    def test_ZBFHubsSetup(self):
        self.step.genStep("Configure spb as hubs.")
        self.__configureHubs()

        self.step.genInfo("Restore Labels")
        self.restoreLabels()

        self.step.genStep("Enable Overlay Manager.")
        self.__enableOverlayManager()

        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()

        self.step.genStep("Add zones: %s." % self.zones)
        self.__addZones(self.zones)

        self.step.genStep("Add Overlays: %s" % self.overlay_name)
        label_ids=[self.get_label_id(label_names=["MPLS"], int_type="wan")[0],self.get_label_id(label_names=["Internet"], int_type="wan")[0]]
        logger.info(label_ids)
        self.addOverlays()

        self.step.genStep("Configure LAN_Zone and WAN_Zone")
        for i in range(3):
            self.updateZoneForDeployment(sps = self.sps[i], interface_name=["lan0", "lan1"], zone_value=1)
            self.updateZoneForDeployment(sps = self.sps[i], interface_name=["wan0", "wan1"], zone_value=2)


    def __configureHubs(self):
        self.step.genStep("configure offshore6-vxb as hub")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.a_ne, post_data={"id": self.a_ne, "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.c_ne, post_data={"id": self.c_ne, "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.d_ne, post_data={"id": self.d_ne, "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.b_ne, post_data={"id": self.b_ne, "networkRole": 1})

    def __enableOverlayManager(self):
        overlay_json ={}
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enable']= True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS,overlay_json)

    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def __disableEnforceOverlay(self):
        list(map(lambda x: x.execute("system enforce-overlay disable"), self.spsessions))

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
