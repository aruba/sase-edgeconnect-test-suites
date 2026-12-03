import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_866_05_publicipdiscoveryforsecondaryiponwaninterfaceonrecreation,
    pytest.mark.TE_866
]

class test_CFD_TE_866_05_publicipdiscoveryforsecondaryiponwaninterfaceonrecreation(SystemVxoaVRFTemp,TestCase):
    """
    VXOA-61996: Validating public ip discovery for secondary ip on wan sub-interface
    on recreation after deltion
    Features: CFD TE-866
    Steps:
    1. Enable NAT on wan1 interface as it is connected to internet.
    2. Create Subinterface to wan1 and enable NAT.
    3. Delete Subinterface to wan1
    4. re-create subinterface to wan1
    5. Validate Public IP discovery is happening
    6. Validate Alarm ('Interfaces with no public IP exists: INET2') is not present in Orch.

    Note: Run Test case test_CFD_866_setup for configuring step 1 and 2.

          Test case will fail as the issue is not fixed yet.
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.vrf_init()
        self.sp1 = ApMgmGlobals.getApplianceByIndex('a')
        self.spsession = ApplianceSession(self.sp1)

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ip = self.tb_para['SP1_wan1_SUBIP']
        self.wanNexthop = self.tb_para['SP1_wan1_nexthop']

        self.rest = GmsRest()
        self.nepk = self.rest.getAppliancesNepk(self.sp1['name'])

    def enabledisableNATFlagUnderDeployment(self,natStatus="auto"):

        self.step.genStep("Under deployment page enable NAT flag for wan1 interfaces on appliances")
        old_rest = applianceGetBySp(RestURL.DEPLOYMENT, self.sp1)
        self.old_rest = copy.deepcopy(old_rest)
        for i in range(1,len(old_rest['modeIfs'])):
            if old_rest['modeIfs'][i]['ifName'] == 'wan1':
                old_rest['modeIfs'][i]['applianceIPs'][0]['behindNAT'] = natStatus
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest, self.sp1)

    def test_CFD_TE_866_05_publicipdiscoveryforsecondaryiponwaninterfaceonrecreation(self):

        self.init()
        self.step.genStep("Delete Sub-interface WAN1:1")
        self.del_sub_interface(self.sp1, 'wan1', self.ip)
        self.step.genStep("Disable NAT on WAN1 interface")
        self.enabledisableNATFlagUnderDeployment(natStatus='none')
        time.sleep(120)

        wanLables = self.rest.getWANLabels()
        if 'INET2' in wanLables:
            self.lableID = wanLables['INET2']
        else:
            self.create_label(type="wan", name='INET2', active=True, topology=0)
            self.lableID = self.get_label_id(label_names=['INET2'], int_type="wan")
        self.enabledisableNATFlagUnderDeployment()
        self.step.genStep("Add sub-interface to wan1")
        self.add_sub_interface(self.sp1,'wan1',self.ip)
        time.sleep(160)

        self.step.genStep("get the interface details from Orch")
        public_ip_rest = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % self.nepk )

        self.step.genStep("Validate public IP is displayed fro Wan1 and Wan1:1 in Orch >> Interface page")
        for ifInfo in public_ip_rest["ifInfo"]:
            if ifInfo["ifname"] == 'wan1':
                assert_true(ifInfo["publicIp"])
            if ifInfo["ifname"] == 'wan1:1':
                assert_true(ifInfo["publicIp"])

        self.step.genStep("Validate Alarm is not raised in Orch")
        resp = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE, {"nePks": [self.nepk]})
        alarm_flag = False
        for alarm in resp:
            if alarm['description'] == 'Interfaces with no public IP exists: INET2':
                alarm_flag = True
                break
        assert_false(alarm_flag, "Alarm 'Interfaces with no public IP exists: INET2' not cleared on orchestrator")

    def add_sub_interface(self,spa, iface, ip):
        '''

        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        update_dep = {
                    "ip": self.ip,
                    "mask": 24,
                    "vlan": "",
                    "subif": None,
                    "wanNexthop": self.wanNexthop,
                    "wanSide": True,
                    "lanSide": False,
                    "dhcp": False,
                    "harden": 3,
                    "behindNAT": "auto",
                    "label": self.lableID,
                    "maxBW": {
                        "outbound": "20000"
                    },
                    "zone": 0,
                    "comment": "",
                    "vrf": 0,
                    "version": '4'
                }
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for i in range(0,len(dep_data["modeIfs"])):  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_data["modeIfs"][i]["ifName"]:
                dep_data["modeIfs"][i]["applianceIPs"].append(update_dep)
                self.step.genStep("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                self.step.genStep("Added sub iface %s with ip %s" % (iface,ip))
                break
        else:
            self.step.genStep("Unable to find the interface %s"%iface)

