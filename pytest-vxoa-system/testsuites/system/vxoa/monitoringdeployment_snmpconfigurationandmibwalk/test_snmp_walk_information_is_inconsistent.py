import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_snmp_walk_information_is_inconsistent
]
class TestSnmpWalkInformationIsInconsistent(SystemVxoaSNMPV3Temp, TestCase):
    """
    VXOA-45060:
    author:wwei

    """
    def init(self):
        self.snmpTrapRec = self.drive_data['snmpTrapRec']

    def test_TestSnmpWalkInformationIsInconsistent(self):
        self.step.genStep("Create Interface lan2 on the spa.")
        data={"sysConfig":{"mode":"bridge","bonding":False,"tenG":False,"maxBW":"200000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":False,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000}},"modeIfs":[{"devNum":"bdg1","ifName":"bvi0","applianceIPs":[{"ip":(lab_credentials.get('ip_1303')),"mask":"24","subif":"0","wanNexthop":(lab_credentials.get('ip_1301')),"dhcp":False,"wanSide":True,"lanSide":True,"brifs":{"wan0":{"label":"1","harden":0,"lanSide":False,"wanSide":True,"behindNAT":"none","maxBW":{"outbound":"4000"}},"lan0":{"label":"4","harden":0,"lanSide":True,"wanSide":False,"behindNAT":"none"}}}]},{"devNum":"bdg2","ifName":"bvi1","applianceIPs":[{"ip":(lab_credentials.get('ip_1308')),"mask":"24","subif":"0","wanNexthop":(lab_credentials.get('ip_1307')),"dhcp":False,"wanSide":True,"lanSide":True,"brifs":{"wan1":{"label":"2","harden":0,"lanSide":False,"wanSide":True,"behindNAT":"none","maxBW":{"outbound":"4000"}},"lan1":{"label":"5","harden":0,"lanSide":True,"wanSide":False,"behindNAT":"none"}}}]},{"devNum":"bdg3","ifName":"bvi2","applianceIPs":[{"ip":(lab_credentials.get('ip_1311')),"mask":"24","vlan":"","subif":"","wanNexthop":(lab_credentials.get('ip_1310')),"dhcp":False,"wanSide":True,"lanSide":True,"brifs":{"wan2":{"label":"","harden":0,"lanSide":False,"wanSide":True,"behindNAT":"none","maxBW":{"outbound":"4000"}},"lan2":{"label":"","harden":0,"lanSide":True,"wanSide":False,"behindNAT":"none"}}}]}],"dpRoutes":[],"reboot":{"reboot_type":"Normal","save_db":True,"clear_nm":False,"next_partition":False,"empty_db":False,"empty_db_err":False,"delay":0}}
        appliancePost("deployment",data)

        self.step.genStep("wait for spa reboot")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        time.sleep(40)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Enable snmp agent on the spa")
        self.spsessions[0].execute("snmp-server enable")

        self.step.genStep("Verify interfaces and Ip addresses.")
        self.Verify_Interfaces_ConfiguredValue()

        self.step.genStep("Reboot spa and verify interfaces and ip addresses again.")
        self.spsessions[0].execute("reboot")

        self.step.genStep("wait for spa reboot")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        time.sleep(20)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.Verify_Interfaces_ConfiguredValue()
        time.sleep(1)

    def Verify_Interfaces_ConfiguredValue(self):
        self.step.genStep("Execute snmpwalk for spa")
        auto5spa_ip = self.drive_data["auto5spa_ip_address"][0]

        self.step.genStep("Note the indexes for the bvi interfaces.")
        walkCmd = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'bvi'" % (auto5spa_ip)
        sResp = self.snmpTrapRec_sess.execute(walkCmd)

        self.step.genStep("Verify bvi0,bvi1,bvi2 in sResp.")

        bvi_sResp_expression = r'IF-MIB::ifName.15 = STRING: (.*)'
        bvi_sResp2_expression = r'IF-MIB::ifName.16 = STRING: (.*)'
        bvi_sResp3_expression = r'IF-MIB::ifName.17 = STRING: (.*)'

        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0429'))):
            bvi_sResp_expression = r'IF-MIB::ifName.57 = STRING: (.*)'
            bvi_sResp2_expression = r'IF-MIB::ifName.58 = STRING: (.*)'
            bvi_sResp3_expression = r'IF-MIB::ifName.59 = STRING: (.*)'
        elif compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0402'))):
            bvi_sResp_expression = r'IF-MIB::ifName.50 = STRING: (.*)'
            bvi_sResp2_expression = r'IF-MIB::ifName.51 = STRING: (.*)'
            bvi_sResp3_expression = r'IF-MIB::ifName.52 = STRING: (.*)'
        elif compareApplianceVersion(self.spsessions[0],'8.3.1'):
            bvi_sResp_expression =r'IF-MIB::ifName.48 = STRING: (.*)'
            bvi_sResp2_expression =r'IF-MIB::ifName.49 = STRING: (.*)'
            bvi_sResp3_expression =r'IF-MIB::ifName.50 = STRING: (.*)'
        elif compareApplianceVersion(self.spsessions[0],'8.1.9'):
            bvi_sResp_expression =r'IF-MIB::ifName.22 = STRING: (.*)'
            bvi_sResp2_expression =r'IF-MIB::ifName.23 = STRING: (.*)'
            bvi_sResp3_expression =r'IF-MIB::ifName.24 = STRING: (.*)'
        else:
            pass

        self.step.genStep(sResp)
        bvi_sResp = re.findall(bvi_sResp_expression, sResp)[0]
        bvi_sResp2 = re.findall(bvi_sResp2_expression, sResp)[0]
        bvi_sResp3 = re.findall(bvi_sResp3_expression, sResp)[0]

        assert_true('bvi0' in bvi_sResp)
        assert_true('bvi1' in bvi_sResp2)
        assert_true('bvi2' in bvi_sResp3)

        self.step.genStep("Verify that indexes.")
        walkCmd_2 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'ipAdEntIfIndex'" % (auto5spa_ip)
        sResp_2 = self.snmpTrapRec_sess.execute(walkCmd_2)

        self.step.genStep("Verify the addresses of bvi0,bvi1,bvi2 in sResp_2")

        expression = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 15'
        expression_2 = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 16'
        expression_3 = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 17'
        walkCmd_3 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 15$'" % (auto5spa_ip)
        walkCmd_4 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 16$'" % (auto5spa_ip)
        walkCmd_5 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 17$'" % (auto5spa_ip)

        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0429'))):
            expression = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 57'
            expression_2 = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 58'
            expression_3 = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 59'
            walkCmd_3 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 57$'" % (auto5spa_ip)
            walkCmd_4 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 58$'" % (auto5spa_ip)
            walkCmd_5 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 59$'" % (auto5spa_ip)
        elif compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0402'))):
            expression = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 50'
            expression_2 = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 51'
            expression_3 = r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 52'
            walkCmd_3 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 50$'" % (auto5spa_ip)
            walkCmd_4 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 51$'" % (auto5spa_ip)
            walkCmd_5 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 52$'" % (auto5spa_ip)
        elif compareApplianceVersion(self.spsessions[0],'8.3.1'):
            expression =r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 48'
            expression_2 =r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 49'
            expression_3 =r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 50'
            walkCmd_3 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 48$'" % (auto5spa_ip)
            walkCmd_4 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 49$'" % (auto5spa_ip)
            walkCmd_5 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 50$'" % (auto5spa_ip)
        elif compareApplianceVersion(self.spsessions[0],'8.1.9'):
            expression =r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 22'
            expression_2 =r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 23'
            expression_3 =r'RFC1213-MIB::ipAdEntIfIndex.(.*) = INTEGER: 24'
            walkCmd_3 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 22$'" % (auto5spa_ip)
            walkCmd_4 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 23$'" % (auto5spa_ip)
            walkCmd_5 = "snmpwalk -mALL -v1 -cpublic %s 1.3.6.1.2.1 | egrep -i 'INTEGER: 24$'" % (auto5spa_ip)
        else:
            pass

        sResp_2_test = re.findall(expression,sResp_2)[0]
        sResp_2_test2 = re.findall(expression_2,sResp_2)[0]
        sResp_2_test3 = re.findall(expression_3,sResp_2)[0]

        assert_true(self.drive_data["auto5spa_bvi_address"][0] in sResp_2_test)
        assert_true(self.drive_data["auto5spa_bvi_address"][1] in sResp_2_test2)
        assert_true(self.drive_data["auto5spa_bvi_address"][2] in sResp_2_test3)

        self.step.genStep("Verify that IP addresses are same as configured values.")
        sResp_3 = self.snmpTrapRec_sess.execute(walkCmd_3)

        self.step.genStep("Verify the addresses of bvi0 in sResp_3")
        sResp_3_test = re.findall(expression, sResp_3)[0]
        assert_true(self.drive_data["auto5spa_bvi_address"][0] in sResp_3_test)

        sResp_4 = self.snmpTrapRec_sess.execute(walkCmd_4)

        self.step.genStep("Verify the addresses of bvi1 in sResp_4")
        sResp_4_test = re.findall(expression_2, sResp_4)[0]
        assert_true(self.drive_data["auto5spa_bvi_address"][1] in sResp_4_test)

        sResp_5 = self.snmpTrapRec_sess.execute(walkCmd_5)

        self.step.genStep("Verify the addresses of bvi2 in sResp_5")
        sResp_5_test = re.findall(expression_3, sResp_5)[0]
        assert_true(self.drive_data["auto5spa_bvi_address"][2] in sResp_5_test)



    def tearDown(self):
        try:
            self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.step.genStep("disable snmp agent on the spa")
            self.spsessions[0].execute("no snmp-server enable")

            self.step.genStep("Delete Interface lan2 on the spa.")
            data={"sysConfig":{"mode":"bridge","bonding":False,"tenG":False,"maxBW":"200000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":False,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000}},"modeIfs":[{"devNum":"bdg1","ifName":"bvi0","applianceIPs":[{"ip":(lab_credentials.get('ip_1303')),"mask":"24","subif":"0","wanNexthop":(lab_credentials.get('ip_1301')),"dhcp":False,"wanSide":True,"lanSide":True,"brifs":{"wan0":{"label":"1","harden":0,"lanSide":False,"wanSide":True,"behindNAT":"none","maxBW":{"outbound":"4000"}},"lan0":{"label":"4","harden":0,"lanSide":True,"wanSide":False,"behindNAT":"none"}}}]},{"devNum":"bdg2","ifName":"bvi1","applianceIPs":[{"ip":(lab_credentials.get('ip_1308')),"mask":"24","subif":"0","wanNexthop":(lab_credentials.get('ip_1307')),"dhcp":False,"wanSide":True,"lanSide":True,"brifs":{"wan1":{"label":"2","harden":0,"lanSide":False,"wanSide":True,"behindNAT":"none","maxBW":{"outbound":"4000"}},"lan1":{"label":"5","harden":0,"lanSide":True,"wanSide":False,"behindNAT":"none"}}}]}],"dpRoutes":[],"reboot":{"reboot_type":"Normal","save_db":True,"clear_nm":False,"next_partition":False,"empty_db":False,"empty_db_err":False,"delay":0}}
            appliancePost("deployment", data)

            self.step.genStep("wait for spa reboot")
            session.waitForAppliancesToReboot([self.spsessions[0]])
            time.sleep(20)
            self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Close spa, spb and SNMP")
            self.spsessions[0].close()
            self.spsessions[1].close()
            self.snmpTrapRec_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)














