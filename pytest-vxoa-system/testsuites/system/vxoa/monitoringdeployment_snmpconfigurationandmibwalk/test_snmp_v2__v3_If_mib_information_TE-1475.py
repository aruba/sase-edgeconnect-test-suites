import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_snmp_ifSpeed_TE1475
]
class TestSnmpIfSpeedTE1475(SystemVxoaSNMPV3Temp, FlowsHelpers ,TestCase):
    """
    VXOA-83364:
    author:Santhosh
    CFD Description :
    Starting from version 9.5.2, SNMP feature enhancements specify that the IfSpeed OID should return the bandwidth configured in the appliance deployment settings,
    rather than the physical interface speed.
    1. Configure the SNMP v2 or V3 on the appliance.
    2.  Appliance should have multiple Vlan on wan and configure the different bandwidth on parent and vlan tagged interfaces wan0, wan0.20 wan0.40
    3. Perform the SNMP walk from TGc to ECVA lan0 interface ip with IF-MIB OID’s. we Should Get the appropriate data  fetched from the appliance ECVA
    4. SNMP V2 : snmpwalk -v 2c -c public <redacted-ip> 1.3.6.1.2.1.2.2.1.2.66
    """


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.snmpTrapRec3 = self.drive_data['snmpTrapRec3']
        self.snmpTrapRec_sess = session.Traffic_Generator({'mgmt_addr':self.snmpTrapRec3[0], 'login':self.snmpTrapRec3[1], 'password':self.snmpTrapRec3[2]})

    def test_snmp_ifSpeed_TE1475(self):
        self.step.genStep("Create SubInterface wan0 on the spa.")
        self.step.genInfo("Configure SNMP on Appliance")
        self.spsessions[0].execute('snmp-server enable')
        self.spsessions[0].execute('write memory')
        sub_if_ip = self.drive_data["sub_interface_ip"][0]
        snmp_ifindex_mib_oid = self.drive_data["SNMP_Ifindex_OID"][0]
        self.configureSubInterfaceOnAppliance('wan0',sp=self.sps[0],ip=sub_if_ip)
        offshore3_ip = self.drive_data["offshore3_ip_address"][0]

        time.sleep(15)
        IfIndex_value = self.getIf_Index_value()
        self.step.genStep("Execute snmpwalk on spa")
        time.sleep(15)
        walkCmd = "snmpwalk -v 2c -c public %s %s.%s " % (offshore3_ip, snmp_ifindex_mib_oid, IfIndex_value)
        self.step.genInfo("Doing SNMP walk on sub interface with command %s " % walkCmd)
        sResp = self.snmpTrapRec_sess.execute(walkCmd)
        self.step.genInfo(sResp)

        match = re.search(r'Gauge32:\s*(-?\d+)', sResp)
        self.step.genInfo(match.group(1))
        assert match.group(1) is not None, "No interface speed value was found in the SNMP output after performing the SNMP walk."

    def getIf_Index_value(self):
        self.step.genInfo("Getting SNMP IfINDEX value of sub interface")
        interface_data = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp=self.sps[0])
        self.step.genInfo(interface_data)
        for i in range(len(interface_data['ifInfo'])):
            if interface_data['ifInfo'][i]['ifname'] == "wan0.100":
                ifIndex_val = interface_data['ifInfo'][i]['ifIndex']
                self.step.genInfo(ifIndex_val)
                return ifIndex_val



    def configureSubInterfaceOnAppliance(self, interface_name=None, vlanIdStart=100,
                                           sp=None,ip=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.step.genInfo("configuring sub interfaces")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {}
                subInterface_data["ip"] = ip
                subInterface_data["mask"] = 24
                subInterface_data["vlan"] = vlanIdStart
                subInterface_data["subif"] = None
                subInterface_data["wanNexthop"] = ""
                subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                subInterface_data["dhcp"] = False
                subInterface_data["harden"]= 0
                subInterface_data["zone"] = 0
                subInterface_data["behindNAT"] = "none"
                subInterface_data["label"] = ""
                subInterface_data["maxBW"] = {"outbound":"4000","inbound":"4000"}
                self.step.genInfo(subInterface_data)
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

        time.sleep(20)
    def tearDown(self):
         try:
             self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
             self.spsessions = [ApplianceSession(x) for x in self.sps]
             self.step.genStep("disable snmp agent on the spa")
             self.spsessions[0].execute("no snmp-server enable")
             self.step.genStep("Close spa and SNMP server")
             self.deleteSubInterfaces([self.spsessions[0]], self.sys_mode)
             self.spsessions[0].close()
             self.snmpTrapRec_sess.close()
         except Exception as e:
             self.step.genWarning("Exception: %s" % e)













