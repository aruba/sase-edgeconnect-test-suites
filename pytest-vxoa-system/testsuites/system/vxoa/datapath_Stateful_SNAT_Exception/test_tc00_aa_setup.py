import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Stateful_SNAT_exceptions,
    pytest.mark.test_tc00_aa_setup
]
class test_tc00_aa_setup(SystemVxoaSystemStatefulSNATexceptionTemp, TestCase):
    """
    VXOA-xxxx:Setup for snat stateful exception.
    1. Create BIO

    author: Natasha
    """

    def test_tc00_aa_setup(self):
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecvb_labels = self.drive_data['ecvb_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.data = {"wan": {"1": {"name": "MPLS1", "active": 'true', "topology": 0},
                        "2": {"name": "INET1", "active": 'true', "topology": 0}},
                "lan": {"4": {"name": "Voice", "active": 'true', "topology": 0},
                        "5": {"name": "Data", "active": 'true', "topology": 0}}}
        self.set_label(data=self.data)
        self.update_deployment_profile(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels)
        self.update_deployment_profile(self.sps[1], interfaces=self.ecvb_intfs, labels=self.ecvb_labels)

        #self.enableSubnetSharing_vrf(self.sps)
        self.spsession.execute("system auto-subnet %s" % 'enable')
        self.spsession1 = ApplianceSession(self.sp2)
        self.spsession1.execute("system auto-subnet %s" % 'enable')
        self.removeBIO()
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])[0]
        self.INET1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][2]])[0]
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': 'label_1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO='Catchall', sps=[self.sp1, self.sp2])
        self.disable_vrf()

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
