import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import math
import random

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_verify_dhcp_server_address_assignment_negative_testcases
]
class TestVerifyDhcpServerAddressAssignmentFromConfiguredIpPool(SystemVxoaDhcpServerISC4NewTemp, DhcpHelpers, TestCase):
    """
    VXOA-59663: Verify that IP assignment with all negative cases
    1. Configure DHCP server without any ip pool on web deployment page
    2. Configure DHCP server with Gateway IP is not same as interface IP
    3. Configure DHCP server with subnet prefix is not in same subnet of interface IP
    4. Configure DHCP server with static ip defined in between ip pool
    5. Configure DHCP server with no subnet defined
    6. Configure DHCP server with invalid dhcp options
    7. Configure DHCP server with ip pool, verify persistence after modification and deletion
    author: <redacted>, bharath
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.gw = ""
        self.ip_pool_range = [[140,160],[150,170]]
        self.no_of_clients = 4
        self.rangeStart = 120
        self.rangeEnd = 130
        self.lease = 3600
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.host = ['static_host1']
        self.staticIp = []
        self.mac = self.getMacAddress(self.interfaceName)
        self.staticMac = ["00:11:22:33:44:55"]
        self.dhcp_options = [[36, 'ieee802-3-encapsulation', 'Boolean', '1212']]

    def test_tc3_verify_dhcp_server_pool_options_negative_cases(self):
        # save init configuration before every changes
        self.orig_interfacecontent = self.tgs[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        lanIp = sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0]


        self.step.genStep(
            "Configure %s as DHCP server without any ip pool on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart='', rangeEnd='', lease=self.lease,
                             ip_pool_range=[], expect_error = True)

        self.step.genStep(
            "Configure %s as DHCP server with Gateway IP is not same as interface IP" % self.lanInterfaceName)

        orig_gw_ip = lanIp.split('.')
        new_gw_ip = '.'.join(orig_gw_ip[:2]) + '.' + str(int(orig_gw_ip[2]) + 1) + '.' + orig_gw_ip[3]
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=new_gw_ip ,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             ip_pool_range=[], expect_error=True)

        self.step.genStep(
            "Configure %s as DHCP server with subnet prefix is not in same subnet of interface IP" % self.lanInterfaceName)
        new_lanIp = lanIp.split('.')
        prefix = '.'.join(new_lanIp[:2]) + '.' + str(int(new_lanIp[2]) + 1)  + ".0/24"
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             prefix = prefix , expect_error=True)

        self.step.genStep(
            "Configure %s as DHCP server with no subnet defined" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             prefix="", expect_error=True)
        
        self.step.genStep(
            "Configure %s as DHCP server with static ip defined in between ip pool" % self.lanInterfaceName)
        static_ip = '.'.join(re.split(r'\.', lanIp)[0:3]) + "." + str(random.randint(self.rangeStart, self.rangeEnd))
        
        self.staticIp.append(static_ip)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             static_ip = True, expect_error=True)

        self.step.genStep(
            "Configure %s as DHCP server with overlapping ip pool" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             ip_pool_range = self.ip_pool_range, expect_error=True)

        alarm_json_data = applianceGet(RestURL.ALARM)
        logger.info(alarm_json_data)
        if "DHCP server mis-configuration" in str(alarm_json_data):
            applianceCliToShell(self.spsessions[0])
            ret = self.spsessions[0].execute("grep dhcpd: /var/log/messages | tail -50")
            #logger.info(str(ret))

            if "dhcpd: Configuration file errors encountered" in str(ret) and re.search(r'lease .* is declared twice!', str(ret)):
                logger.info('===================passed=====================')
        else:
            logger.info('no alarams related to dhcp')

        self.step.genStep('Restore settings.')
        self.step.genInfo("Restore deployment for appliance.")
        self.step.genInfo(self.orig_deploymentjson)
        ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
        self.step.genInfo("%s" % ret)

        self.tgs[1]['tgsess'].execute('killall dhtest')

        #self.disableDHCPServer(interfaceNO=self.lanInterfaceNO)
        self.step.genStep(
            "Configure %s as DHCP server with invalid dhcp options" % self.lanInterfaceName)

        ip_pool_range = [[140, 150], [151, 170], [171, 200]]
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             ip_pool_range=ip_pool_range, options=self.dhcp_options)

        alarm_json_data = applianceGet(RestURL.ALARM)
        logger.info(alarm_json_data)
        if "DHCP server mis-configuration" in str(alarm_json_data):
            applianceCliToShell(self.spsessions[0])
            ret = self.spsessions[0].execute("grep dhcpd: /var/log/messages | tail -50")
            logger.info(str(ret))

            if "dhcpd: Configuration file errors encountered" in str(ret):
                logger.info('===================passed=====================')
        else:
            logger.info('no alarams related to dhcp')

        self.step.genStep('Restore settings.')
        self.step.genInfo("Restore deployment for appliance.")
        self.step.genInfo(self.orig_deploymentjson)
        ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
        self.step.genInfo("%s" % ret)

        self.tgs[1]['tgsess'].execute('killall dhtest')

        
        self.step.genStep(
             "Configure %s as DHCP server with ip pool, verify persistence after modification and deletion" % self.lanInterfaceName)

        # logger.info(sys_info)
        json_data = applianceGet(RestURL.DEPLOYMENT)

        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             ip_pool_range=ip_pool_range)
        time.sleep(30)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        logger.info(ret)
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        clients = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                                sessioninterface=self.lanInterfaceName,
                                                no_of_clients=self.no_of_clients)

        self.step.genStep(
            "Modify ip pool DHCP server on web deployment page")

        new_modified_ip_pool_range = [[140, 145], [146, 170]]

        interfaceNO = self.lanInterfaceNO
        j = 0
        for i in new_modified_ip_pool_range:
            #json_data["modeIfs"][interfaceNO]["applianceIPs"][0][u"dhcpd"][u"server"][u"ip_range"][j] = {}
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["start"]  = '.'.join(
                re.split(r'\.', lanIp)[0:3]) + "." + str(i[0])
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][j]["end"] = '.'.join(
                re.split(r'\.', lanIp)[0:3]) + "." + str(i[1])
            j = j+1

        validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

        self.step.genStep(
            "Delete ip pool DHCP server on web deployment page:")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ""
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ""
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
        validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        self.step.genInfo("%s" % validate)
        if re.search(r"DHCP server must have at leaset one IP Pool", validate['err']):
            self.step.genInfo('Error Captured- Configure atleast one IP pool')
        else:
            self.step.genInfo('No error captured')

        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, clients=clients)
        ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
        self.after()



    def restoreTgNetwork(self, tg, defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list([tg['tgsess'].execute("ip route add %s" % x) for x in defaultRoute])
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
            "\r".join(orig_interfacecontent), interfaceNO))

        self.restartInterface(tg, interfaceName)

    def tearDown(self):
            try:
                self.step.genStep('Restore settings.')
                self.step.genInfo("Restore deployment for appliance.")
                self.step.genInfo(self.orig_deploymentjson)
                ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
                self.step.genInfo("%s" % ret)
                self.step.genStep("Restore TG network.")
                self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent, self.interfaceNO,
                                          self.interfaceName)

                list([x.close() for x in self.spsessions])
                clearAllTgInfos(self.tgs)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)



