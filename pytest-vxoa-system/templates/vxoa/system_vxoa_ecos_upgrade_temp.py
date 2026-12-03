import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.vrcli import *
import os
from retry import retry
import time
from datetime import datetime
import pytz
import subprocess


class SystemVxoaEcosUpgradeTemp(SystemVxoaTemp,FlowsHelpers):
    """
    EcosUpgradeTemp
    Author:Jkumar
    """

    def init(self):
        # self.step = StepGenerator(self.__class__.__doc__)
        self.allspsessions = []
        self.appliance_names = []
        self.appliance_ips = []
        self.spsession = {}
        self.sps=[]
        self.gmsrest = GmsRest()
        if self.sps_name:self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        #self.sps = ApMgmGlobals.getallAppliance()
        if self.sps:
            for sp in self.sps:
                app_sess = ApplianceSession(sp)
                self.allspsessions.append(app_sess)
                self.spsession[sp['name']] = app_sess
                self.appliance_names.append(sp['name'])
                self.appliance_ips.append(sp['mgmt_addr'])
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # BASE_VXOA_BRANCH=<redacted-ip>_90052
        self.base_vxoa_version = os.environ['BASE_VXOA_BRANCH']
        self.appliance_index = ['a', 'b']
        # self.vrs_name = ['VR1','VR2','VR3','VR4','VR5','VR6','VR7']
        if self.vrs_name:self.vrs = createSpecificVRInfo(self.vrs_name)
        self.ports = ['0']
        self.flow_count=1
        self.flow_index = 0
        # self.tgs = createSpecificTgInfos(['TGA2','TGB1','TGB2'], 'full')
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # if self.vrs_name: self.vrs = createSpecificVRInfo(self.vrs_name)

    def get_backup_filename(self,ecos_version=None,app_names=None,date=None):
        return ecos_version + "-" + app_names + date

    def restore_backup_config(self,ecos_version=None,app_names=None,sps=None,dbName=None):
        restore_url = "configdb/restore"
        for i,sp in enumerate(sps):
            if dbName == "initial":
                backup_Name =  ecos_version+"-"+app_names[i]+"_Golden_Config_DND"
            else:
                backup_Name = ecos_version+"-"+app_names[i]+self.date_of_backup
            self.step.genStep("Backup file:%s" % backup_Name)
            data_3 = {
                "dbName": backup_Name
            }
            appliancePostBySp(restore_url, data_3, sp)
            time.sleep(10)

    def remove_old_config_from_cli(self,ecos_version=None,app_names=None,sp_session=None):
        for i, session in enumerate(sp_session):
            file_name = ecos_version + '-' + app_names[i].lower()+self.date_of_backup+"*"
            file_name1 = ecos_version + "-" + app_names[i] + "_Golden_Config_DND.bak*"
            applianceCliToShell(session)
            session.execute("rm -rf /config/db/%s" % file_name)
            time.sleep(5)
            session.execute("rm -rf /config/db/%s" % file_name1)
            applianceShellToCli(session)
    def scp_backedup_config_files_to_applaiance(self,ecos_version=None,app_names=None,sps=None):
        toolspath = None
        pythonpath = os.environ["PYTHONPATH"]
        self.step.genStep("scp backedup config files to applaiance")
        for path in pythonpath.split(":"):
            if "/test_tools" in path or "/tools" in path and "selenium" not in path:
                toolspath = path
                logger.info("%s" % toolspath)
        if toolspath is None:
            logger.error("toolspath is empty. please check the pythonpath")
            sys.exit(1)
        for i, sp in enumerate(sps):
            try:
                self.allspsessions[i].execute("ssh server permit-scp-sftp")
                time.sleep(20)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
                time.sleep(5)
            file_name = ecos_version+'-'+ app_names[i].lower()+self.date_of_backup
            abs_file_path = toolspath + "/ECOS_backup_config/%s/%s" % (ecos_version,file_name)
            try:
                logger.info("abs file path:%s" % abs_file_path)
                command = ['sshpass','-p','admin','scp','-o KexAlgorithms=diffie-hellman-group14-sha256,diffie-hellman-group14-sha1', '-o StrictHostKeyChecking=no',abs_file_path,'admin@%s:/config/db' % sp['mgmt_addr']]
                result=subprocess.run(command)
                logger.info("result:%s" % result)
                assert_true(result.returncode == 0, "scp failed")
                # assert_true(result['stderr']==None)
            except Exception as e:
                print(e)
                logger.error("%s config file scp failed" % file_name)
                sys.exit()


    def current_running_config_file(self, sps=None):
        # for i, sp in enumerate(sps):
        #     backup_config_name = ecos_version + "-" + app_names[i] + self.date_of_backup
        result = applianceGetBySp("configdb/backup?_=%s" % int(time.time()), sps)
        for entry in result:
            if entry['active'] == True:
                self.step.genStep('backup active:%s' % entry['dbName'])
                return entry['dbName']
            # assert_true(found,'Excepted backup config not found')


    def verify_correct_backup_restoration(self,ecos_version=None,app_names=None,sps=None):
        self.step.genStep('verify correct backup restored on :%s' % app_names)
        for i, sp in enumerate(sps):
            backup_config_name = ecos_version + "-" + app_names[i]+self.date_of_backup
            result = applianceGetBySp("configdb/backup?_=%s" % int(time.time()),sp)
            found = False
            for entry in result:
                if entry['dbName'] == backup_config_name:
                    if entry['active'] == True:
                        self.step.genStep('Excepted backup is active:%s' % backup_config_name)
                        found = True
                        break
            #assert_true(found,'Excepted backup config not found')
        return found
            #logic to verify the active config

    @retry(Exception, delay=10, tries=10)
    def verify_ospf_state(self,sp=None,segment='Default',interface=None,appliance_nw=None,neighbour_nw=None,
                          appliance_nw_denied=False,vr_sess=None):
        try:
            self.step.genStep("verfiy ospf state on sp")
            #out = applianceGetBySp(RestURL.OSPF_NEIGHBOR_STATE, self.sps[0])
            segment_id = str(self.get_segment_id(segment))
            out = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
            for i in range (0,out["neighborCount"]):
                self.step.genStep("ospf deatils:%s" % out["neighborState"][i])
                if (out["neighborState"][i]["oper_status"] == "Up") and (out["neighborState"][i]["interfaceName"] == interface):
                    assert_true(out["neighborState"][i]["interfaceName"] == interface)
                    assert_true(out["neighborState"][i]["oper_status"] == "Up")

            # self.step.genStep("ospf deatils:%s" % out["neighborState"][0])
            # assert_true(out["neighborState"][0]["interfaceName"] == interface)
            # assert_true(out["neighborState"][0]["oper_status"] == "Up")
            if neighbour_nw is not None:
                routes = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
                logger.info(routes)
                for entry in routes['subnets']['entries']:
                    flag=False
                    if entry['state']['prefix'] == neighbour_nw + "/24":
                        self.step.genInfo("routes are learned via ospf")
                        flag=True
                        break
                if flag==False:
                    assert_true(False,'routes not learned')
            if appliance_nw is not None:
                self.step.genInfo("Add a static route in route map and verfiy routes on VR")
                output = vr_sess.execute('terminal length 512')
                output = vr_sess.execute('show ip route')
                logger.info(output)
                if appliance_nw_denied:
                    assert_false("%s/24" % appliance_nw in output)
                    self.step.genInfo("denied nw is %s" % appliance_nw)
                else:
                    assert_true("O E2     %s/24" % appliance_nw in output)
                    self.step.genInfo("advtertised nw is %s" % appliance_nw)

        except Exception as error:
            logger.info(error)
            raise

    @retry(Exception, delay=10, tries=10)
    def verify_bgp_state(self,session=None,sp=None,nbr_ip=None,local_ip=None,denied_nw=None,inbound_denied_ip=None,vr_sess=None
                         ,advertised_nw=None):
        try:
            # nbr_ip = "<redacted-ip>"
            exp_status = "Established"
            self.step.genInfo("Check and verify BGP Peer [%s] status should be expected: %s" % (nbr_ip, exp_status))
            #bgp_data = applianceGetBySp(RestURL.BGP_CONFIG_NEIGHBOR, sp)
            #applianceCliToShell(self.allspsessions[0])
            output = session.execute("show bgp neighbors", timeout=90)
            ret_output=re.findall('^\s+%s.*$' % local_ip , output,re.M|re.I)
            self.step.genInfo("bgp_data: %s" % ret_output)
            assert_true(str(exp_status) in str(ret_output).strip())
            vr_sess.execute('terminal length 0')
            # # applianceShellToCli(self.allspsessions[0])<redacted-ip>
            if advertised_nw is not None:
                self.step.genInfo("verify routes on VR")
                output = vr_sess.execute('show ip bgp')
                logger.info(output)
                assert_true("%s/24" % advertised_nw in output)
            if denied_nw is not None:
                self.step.genInfo("Add a static route to deny in route map and verfiy routes on VR")
                output = vr_sess.execute('show ip bgp')
                logger.info(output)
                assert_true("%s/24" % denied_nw not in output)
            if inbound_denied_ip is not None:
                routes = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
                logger.info(routes)
                for entry in routes['subnets']['entries']:
                    if entry['state']['prefix'] == inbound_denied_ip + "/32":
                        self.step.genInfo("routes are learned via BGP")
                        assert_true(False)
        except Exception as error:
            logger.info(error)
            raise

    def verifyVRRPConfigByRest(self, exp_cfg={}, sps=[0, 1]):
        exp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 1,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1994')),
                    "adv_timer": 1,
                    "priority": 132,
                    "preempt": True,
                    "auth": "",
                    "desc": ""
                }
            },
            '1': {
                '10': {
                    "group_id": 1,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1994')),
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": ""
                }
            }
        }
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for key, sp in enumerate(sps):
            # self.step.genStep("Verify VRRP configuration on appliance %s by REST API" % sp['name'])
            vrrp_rest = applianceGetBySp(RestURL.VRRP, self.sps[sp])
            self.step.genInfo(vrrp_rest)
            # for key in range(0,2):
            exp_vrrp = exp_cfg[str(key)]["10"]
            # vrrp_rest = vrrp_rest[str(key)]["10"]
            for num, act_vrrp in enumerate(vrrp_rest):
                # if int(act_vrrp['groupId']) == int(key):
                # self.step.genInfo('num: %s' % num)
                # self.step.genInfo('exp vrrp: %s' % exp_vrrp)
                # self.step.genInfo('act vrrp: %s' % act_vrrp)
                assert_equal(str(act_vrrp['interface']), str(exp_vrrp['interface']))
                assert_equal(str(act_vrrp['enable']).lower(), str(exp_vrrp['enable']).lower())
                assert_equal(str(act_vrrp['vipaddr']), str(exp_vrrp['vipaddr']))
                assert_equal(str(act_vrrp['adv_timer']), str(exp_vrrp['adv_timer']))
                assert_equal(str(act_vrrp['priority']), str(exp_vrrp['priority']))
                assert_equal(str(act_vrrp['preempt']), str(exp_vrrp['preempt']))

                # assert_equal(str(act_vrrp['auth']), str(exp_vrrp['auth']))
                # assert_equal(str(act_vrrp['desc']), str(exp_vrrp['desc']))

    def verify_dhcp_server(self):
        #self.spsession=self.allspsessions
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.allspsessions[0])
        ret = self.allspsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.allspsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.verifyDHCPRequestPackage(session=self.allspsessions[0], tg=self.tgs[0], interfaceNO=1,
                                      sessioninterface='lan0')
        self.verifyDHCPReleasePackage(session=self.allspsessions[0], tg=self.tgs[0], interfaceNO=1,
                                      sessioninterface='lan0')
        self.verifyDHCPRequestPackage(session=self.allspsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface='lan0')
        self.verifyDHCPReleasePackage(session=self.allspsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface='lan0')
    def verify_dhcp_failover(self):
        try:
            self.allspsessions[1].execute('interface lan0 shutdown')
            time.sleep(60)
            self.step.genStep("Verify that DHCP Server process is started")
            applianceCliToShell(self.allspsessions[0])
            ret = self.allspsessions[0].execute(" ps -ef | grep dhcpd")
            applianceShellToCli(self.allspsessions[0])
            assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
            self.verifyDHCPRequestPackage(session=self.allspsessions[0], tg=self.tgs[0], interfaceNO=1,
                                          sessioninterface='lan0')
            self.verifyDHCPReleasePackage(session=self.allspsessions[0], tg=self.tgs[0], interfaceNO=1,
                                          sessioninterface='lan0')
            self.verifyDHCPRequestPackage(session=self.allspsessions[0], tg=self.tgs[1], interfaceNO=1,
                                          sessioninterface='lan0')
            self.verifyDHCPReleasePackage(session=self.allspsessions[0], tg=self.tgs[1], interfaceNO=1,
                                          sessioninterface='lan0')
        except Exception as e:
            logger.info("Seeing an exception")
        finally:
            self.allspsessions[1].execute("no interface lan0 shutdown")
            time.sleep(60)

    def verify_dhcp_realy(self):
        self.verifyDHCPRealyRequestPackage( tg=self.tgs[0], interfaceNO=1)
        self.verifyDHCPRealyReleasePackage( tg=self.tgs[0], interfaceNO=1)

    def verifyDHCPRealyReleasePackage(self,tg, interfaceNO):
        self.step.genStep("Verify DHCP Realy functionality")
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), "1"))

    def verifyDHCPRealyRequestPackage(self,tg, interfaceNO):
        self.step.genStep("Verify DHCP Realy functionality")
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('dhtest -m %s -i eth%s -V -T 300' % (str(tg_config[0][0]), "1"))
        # dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
        response = tg['tgsess'].execute(
            'dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), "1"))
        self.step.genInfo('response:%s' % response)
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        assert_true(("DHCP Relay agent IP - " + lab_credentials.get('ip_1905')) in response)
        assert_true(("DHCP server  - " + lab_credentials.get('ip_2005')) in response)
        # self.acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()


    def verifyDHCPRequestPackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('dhtest -m %s -i eth%s -V -T 300' % (str(tg_config[0][0]), "1"))
        # dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
        response = tg['tgsess'].execute(
            'dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), "1"))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(messResult)
        self.verifyDhcpClientMessages(response)
        self.acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()
        self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip, state='active')
    def get_tg_config(self, tg, interface):
        tgConfig = []
        tg['tgsess'].execute("clear")
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        return tgConfig

    def verifyDHCPReleasePackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP release functionality")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("tcpdump -i %s -s 0 -w ~/222target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), "1"))
        # dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -r
        response = tg['tgsess'].execute(
            'dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), "1"))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 222target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip, state='free')
    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        assert_true(acquired_ip != "")

    def verifyDhcpServerMessage(self, message, is_renew=False):
        if not is_renew:
            assert_true("DISCOVER" in message or "Discover" in message)
            assert_true("OFFER" in message or "Offer" in message)
        assert_true("REQUEST" in message or "Request" in message)
        assert_true("ACK" in message)

    def getDhcpLeaseByIp(self, leaseIpAddress=''):
        self.step.genStep("Get DHCP Lease by IP %s on Appliance via rest api" % leaseIpAddress)
        assert_true(leaseIpAddress != '')
        dhcp_lease = {}
        for i in range(30):
            rest = applianceGetBySp(RestURL.DHCP_LEASES,self.sps[0])
            self.step.genInfo("DHCP Lease Rest Data: %s" % rest)
            if leaseIpAddress in rest:
                dhcp_lease = rest[leaseIpAddress]
                break
            else:
                time.sleep(1)
        return dhcp_lease

    def verifyDhcpLeaseState(self, acuired_ip, state, loop=30):
        if compareVersion(self.vxoa_release_version, (lab_credentials.get('ip_0441'))) and state == 'free':
            self.step.genInfo("VXOA-73011 from 9.5.2 Onwards, the behaviour is changed, only the active leases will be shown")
            assert_true(True)
        else:
            for i in range(loop):
                dhcp_lease = self.getDhcpLeaseByIp(acuired_ip)
                if len(dhcp_lease) == 0:
                    time.sleep(1)
                elif "state" in dhcp_lease:
                    if dhcp_lease['state'] != state:
                        time.sleep(1)
                    else:
                        break
                else:
                    break
            assert_true(dhcp_lease['state'] == state or dhcp_lease['state'] == 'backup')

    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_segments(self, detail=True):
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        if detail is True:
            return list(segments.values())
        else:  # Return only segment ids
            return list(segments.keys())
    def execute_cmds_on_VR(self, vr_sess, cmds=None):
        if cmds:
            logger.info(cmds)
            list(map(lambda x: vr_sess.execute(x), cmds))

    def verify_vrrp_with_traffic_test(self):
        self.verifyVRRPConfigByRest()
        self.sendallTraffic(src_ip=self.tb_params['TGB1-ETH1'], dst_type='internet', src='TGB1', internet_ip=(lab_credentials.get('ip_0385')))
        assert_true(self.verifyFlowsCount(1, src_ip=self.tb_params['TGB1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), sp=self.sps[0]))
        self.abortTraffic(only_source=True)

    def verify_inter_zbf_ping_on_default_segment(self,sp=None):
        self.sendallTraffic(src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], src='TGA3',dst='TGE1')
        self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], sp=sp)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Map Name',
             'value': 'lan_zone to Default (8_0)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], port="0", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def verify_inter_segment_nat(self,sp=None):
        self.sendallTraffic(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGD1-ETH1'], src='TGA2',
                            dst='TGD1')
        # self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'],
        #                       sp=sp)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Map Name',
             'value': 'Default to Default (3_1)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'red (2)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'blue (1)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGD1-ETH1'], port="0", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def verify_log_remote_syslog_server(self,session=None,sp=None):
        self.step.genStep("configured remote log receiver as tga2 on ecva2 and verify log on tg")
        self.verifylogging(session=session, log_enable=True,sp=sp)
        # out = session.execute("cat /var/log/messages | grep %s" % sp['name'])
        # # logger.info(out)
        # assert_true(sp['name'] in out,"no remote log found")
        # session.execute("< /var/log/messages")

    def clearLogs(self, tg=''):
        self.step.genInfo("Clear log file")
        if tg == '':
            tg = self.tgs[0]['tgsess']
        # self.clear_buffer(self.tgs[0]['tgsess'])
        tg.execute("> /var/log/messages")
    def verifylogging(self, session=None, sp=None, log_enable=True):
        self.clear_buffer(session)
        self.clearLogs()
        time.sleep(5)
        if sp == None:
            sp = self.sps[0]

        #ecv_logs = self.tgs[0]['tgsess'].execute('tail -n 20 /var/log/messages | grep %s' % sp['name'])
        tg_cli_execute = ["pkill tail","> /etc/out.txt","tail -f -n 1 /var/log/messages | grep %s >> /etc/out.txt&"%sp['name'],"cat /etc/out.txt"]

        for cli_cmd in tg_cli_execute:
            self.clear_buffer(session)
            out = session.execute(cli_cmd)
        '''
        out= session.execute("pkill tail")
        logger.info(out)
        out= session.execute("> /etc/out.txt")
        logger.info(out)
        out1=session.execute("tail -f -n 1 /var/log/messages | grep %s >> /etc/out.txt&"%sp['name'])
        logger.info(out1)
        time.sleep(2)
        ecv_logs = session.execute("cat /etc/out.txt")
        '''
        ecv_logs = out
        logger.info(ecv_logs)

        if log_enable:
            self.step.genInfo("Verify log file that it has logs from %s" % sp['name'])
            assert_true(ecv_logs)
            self.step.genInfo("Logs from %s is present in remote server log" %sp['name'])
        else:
            self.step.genInfo("Verify log file that it has no logs from %s" % sp['name'])
            assert_false(ecv_logs)
            self.step.genInfo("Logs from %s is not present in remote server log as expected" % sp['name'])

    def verify_segmentation(self,sp=None):
        self.sendallTraffic(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], src='TGA2',
                            dst='TGC1')
        # self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'],
        #                       sp=sp)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'red (2)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'red (2)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], port="0", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)


    def verify_NAT_of_internet_traffic(self,sp=None):
        self.sendallTraffic(src_ip=self.tb_params['TGE1-ETH1'], dst_type='internet', src='TGE1', internet_ip=(lab_credentials.get('ip_0385')))
        nat_ip=(lab_credentials.get('ip_2202'))
        # self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'],
        #                       sp=sp)
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'NAT type',
             'value': 'source-nat'
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'NAT IP',
             'value': nat_ip
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'Original IP',
             'value': self.tb_params['TGE1-ETH1']
             }
        ]
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), port="0", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))
        self.validate_ping_traffic(ping_src_sess=self.traffic_src_sess)
        self.abortTraffic(only_source=True)

    def verify_SAAS_NAT_of_internet_traffic(self,sp=None):
        self.step.genStep(('Ping ' + lab_credentials.get('ip_0385') + ' and verify NAT on flow page'))
        self.sendallTraffic(src_ip=self.tb_params['TGB3-ETH1'], dst_type='internet', src='TGB3', internet_ip=(lab_credentials.get('ip_0385')))
        nat_ip=(lab_credentials.get('ip_2201'))
        # self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'],
        #                       sp=sp)
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'Policy NAT',
             'flow_field': 'NAT type',
             'value': 'source-nat'
             },
            {'section': 'NAT',
             'sub_section': 'Policy NAT',
             'flow_field': 'NAT IP',
             'value': nat_ip
             },
            {'section': 'NAT',
             'sub_section': 'Policy NAT',
             'flow_field': 'NAT direction',
             'value': 'outbound'
             }
        ]
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGB3-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), port="0", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def verify_Branch_NAT_of_inbound_traffic(self,sp=None):
        original_ip = (lab_credentials.get('ip_2027'))
        self.sendallTraffic(src_ip=self.tb_params['TGB3-ETH1'], dst_ip=original_ip, src='TGB3',
                            dst='TGC2')

        # self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGA3-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'],
        #                       sp=sp)
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'NAT type',
             'value': 'dest-nat'
             },
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'NAT IP',
             'value': self.tb_params['TGC2-ETH1']
             },
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'Original IP',
             'value': original_ip
             }
        ]
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGB3-ETH1'], dst_ip=original_ip, port="0", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def verify_appliance_regioons(self,appliance_regioons=None):
        self.step.genInfo("exp regions mapping:%s" % appliance_regioons)
        for entry in appliance_regioons:
            #REGIONS_APP
            nepk=self.gmsrest.getAppliancesNepk(entry[0])
            out = getGmsRestSession(GmsRestURL.REGIONS_APP_NEPK % nepk)
            self.step.genInfo("Actual config -> APP Name:%s Region_config:%s" % (entry[0],out))
            assert_true(entry[1]==out["regionName"],'region mismatch after upgrade')

    def verify_dns_proxy_with_traffic(self,sp=None,session=None):
        """- Configured loopback interface on ecva2 appliance red segment
        Orch > DNS proxy > enable DNS proxy > select loopback interface > server A address as <redacted-ip> and server B addresses as <redacted-ip>
        - Tga2: vi /etc/resolv.conf > configure nameserver
        - Tga2 : dig www.yahoo.com   ¬¬¬
        """
        servers=[(lab_credentials.get('ip_0013')),(lab_credentials.get('ip_0383'))]
        nepk=self.gmsrest.getAppliancesNepk(sp['name'])
        output=getGmsRestSession(GmsRestURL.DNS_PROXY_CONFIG % nepk)
        assert_true(output['0']['profile']['profile_A']['servers']==servers[0],"server not found")
        assert_true(output['0']['profile']['profile_B']['servers'] == servers[1], "server not found")
        # tgs=createSpecificTgInfos(['TGA2'],'full')
        dig_output = session.execute("dig www.yahoo.com")
        #dig_output = session.execute("dig www.yahoo.com")
        assert_true("ANSWER SECTION:" in dig_output,"dns not resloved")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': servers[0]
             }
        ]
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=(lab_credentials.get('ip_3044')), dst_ip=servers[0], port="53", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        dig_output = session.execute("dig www.google.com")
        assert_true("ANSWER SECTION:" in dig_output, "dns not resloved")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': servers[1]
             }
        ]
        logger.info(expected_flow_details)
        self.verifyFlowDetail(src_ip=(lab_credentials.get('ip_3044')), dst_ip=servers[1], port="53", sp=sp,
                              multiple_details=True,
                              expected_flow_details=expected_flow_details)
    def verify_firewall_mode(self):
        self.ne = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ne)
        assert_true(self.json_data['modeIfs'][2]['applianceIPs'][0]['harden']==1,"wan1 fw mode is not harden")
        assert_true(self.json_data['modeIfs'][3]['applianceIPs'][0]['harden'] == 0, "wan2 fw mode is not harden")
        assert_true(self.json_data['modeIfs'][4]['applianceIPs'][0]['harden'] == 3, "wan3 fw mode is not harden")
        self.step.genStep('Verify ping to Tgb3 from Tge1 (as there is only 1 wan interface to tgb3 from ecve1 which is hardened)')
        self.sendallTraffic(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB3-ETH1'], src='TGE1',
                            dst='TGB3')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'to_eupval-ecvb2_DefaultOverlay'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB3-ETH1'], port="0",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def verify_subnets_are_shared_from_Spokes_to_Hub(self):
        routes = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])['subnets']['entries']
        routes_match = [(lab_credentials.get('ip_2200') + '/24'), (lab_credentials.get('ip_1989') + '/24')]
        flag = 0
        for entry in routes:
            if entry['state']['prefix'] == routes_match[flag]:
                logger.info(entry)
                flag += 1
                if flag == 2: break
            continue
        assert_true(flag == 2, "2 subnet from spoke not found")


    def config_to_rotate_ipsec_key(self):
        t = time.time()
        starts_from = str(t).split(".")[0]
        pst_date_time= datetime.now(pytz.timezone('US/Pacific'))
        pst_time = str(pst_date_time).split(" ")[1].split(":")
        hour = pst_time[0]
        min = str(int(pst_time[1])+3)
        self.step.genStep("time:%s hr:%s min:%s" % (pst_time, hour, min))
        if int(min)>59:
            hour = str(int(hour)+1)
            min = str(int(min)-59)
        self.step.genStep("time:%s hr:%s min:%s" %(pst_time,hour,min))
        rotate_key={"persistSeed": True, "seedLifeTimeDuration": 0,
         "maxActivationWaitTime": 0,
         "scheduleConfig": {
             "enabled": True,
             "schedule": {
                 "recurrence": {
                     "daily": {
                         "everyDay": True,
                         "everyWeekDay": False,
                         "occursAt": {
                             "hour": hour,
                             "minute": min
                         }
                     }
                 },
                 "effectiveTime": starts_from
             },
         }
         }
        return rotate_key

    def revert_key_rotation_changes(self):
        t = time.time()
        starts_from = str(t).split(".")[0]
        rotate_key = {"persistSeed": True, "seedLifeTimeDuration": 0,
                      "maxActivationWaitTime": 0,
                      "scheduleConfig": {
                         "enabled": True,
                         "schedule": {
                        "recurrence": {
                          "monthly": {
                            "type1": {
                              "firstDayOfEveryMonth": True
                            },
                            "occursAt": {
                              "hour": 1,
                              "minute": 0
                            }
                          }
                        },
                        "effectiveTime": starts_from
                      }
                      }
                      }
        postGmsRestSession(GmsRestURL.IKELESSCONFIG, rotate_key)

    @retry(Exception, delay=30, tries=10)
    def verify_key_rotation_in_audit_log(self):
        try:
            AuditLog = self.__getAuditLog(duration=15)
            Name = 'Update IPSec UDP key'
            flag = 0
            for log in AuditLog:
                if Name == log['name']:
                    self.step.genInfo('log:%s' % log)
                    flag += 1
                    if flag == 8: break
            if flag == 8:
                self.step.genInfo("Successfully changed the IPsec pre-shared key")
                assert_true(flag == 8, "IPsec pre-shared key Rotation AuditLog Found")
            else:
                assert_true(False)

        except Exception as e:
            raise e

    def __getAuditLog(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        # for log in result:
        #     self.step.genInfo(log)
        return result
    def sendsslTraffic(self, tg=None, domain=None):
        self.step.genStep("Start openssl traffic from tga")
        if tg is None:
            tg = self.src_sess1
        if domain is None:
            domain = self.domain_ping
        openssl_data = tg.execute("timeout 30 openssl s_client -connect %s:443 &" % domain)
        #openssl_data = sp.execute("curl -I -k https://%s &" % domain)
        self.step.genInfo(openssl_data)
        time.sleep(5)


    def verify_bfd_state(self, sp, segment="Default", local_ip=None, remote_ip=None, local_intf=None, state="Up", iterations=10):
        for i in range(iterations):
            url = RestURL.BFD_STATE
            rest_data = applianceGetBySp(url, sp)
            logging.info("bfd state information: %s" % rest_data)
            vrf_id = self.get_segment_id(segment=segment)
            session_found = False
            for session in rest_data["bfdSessions"]:
                actual_vrf_id = session['vrfId']
                actual_local_ip = session['localAddress']
                actual_remote_ip = session['remoteAddress']
                actual_interface = session['interface']
                if actual_vrf_id == vrf_id and actual_local_ip == local_ip and \
                   actual_remote_ip == remote_ip and actual_interface == local_intf:
                    session_found = True
                    break
            if state == "Up":
                if session_found:
                    break
            elif state == "Down":
                if not session_found:
                    break
            time.sleep(10)
        if state == "Up":
            assert_true(session_found, "BFD session not as expected")
            return session
        elif state == "Down":
            assert_false(session_found, "BFD session not as expected")


    def enable_bfd_globally(self, sp, enable=True, segment="Default", min_tx=300, min_rx=300, multiplier=3):
        segment_id = self.get_segment_id(segment=segment)
        rest_url = RestURL.BFD_CONFIG % segment_id
        rest_data = {
            "enable": enable,
            "minTxInterval": min_tx,
            "minRxInterval": min_rx,
            "detectMultiplier": multiplier
        }
        appliancePostBySp(rest_url, rest_data, sp)

    def configNexthopForSubLan(self,sps, sub_interfaces, vlan, interface_name='lan0'):
        self.step.genInfo("Configure nexthop for sub interface with IPSLA.")
        is_Lan = False
        if interface_name.startswith("lan"):
            is_Lan = True
        json_data = {
          "ip":  sub_interfaces,
          "mask": "24",
          "vlan": vlan,
          "subif": None,
          "wanNexthop": None,
          "wanSide": not is_Lan,
          "lanSide": is_Lan,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {},
          "zone": 0
        }
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(json_data)
                break
        self.step.genInfo(self.deploy)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deploy, sps)
        self.step.genInfo(ret)

    def configBgp(self, sp, segment='Default', asn=100, rtr_id=(lab_credentials.get('ip_0013')), graceful_restart=False, max_restart_time=120, stale_path_time=150, as_path_propagate=False, enable_gms_marked=False):
        self.step.genStep('Configuring BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = {
                    "asn": asn,
                    "enable": True,
                    "enable_gms_marked": enable_gms_marked,
                    "graceful_restart_en": graceful_restart,
                    "log_nbr_msgs": True,
                    "max_restart_time": max_restart_time,
                    "remote_as_path_advertise": as_path_propagate,
                    "rtr_id": rtr_id,
                    "stale_path_time": stale_path_time
                    }
        segment_id = self.get_segment_id(segment)
        appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, rest_data, sp)

    def addBgpPeer(self, sp, segment='Default', peer_ip=None, local_interface='any', peer_asn=None, peer_type='Branch', enable=True, next_hop_self=False, rtmap_inbound='default_rtmap_bgp_inbound_br',
                       rtmap_outbound='default_rtmap_bgp_outbound_br', keep_alive_timer=30, hold_timer=90, md5_passwd='', export_map=4294967295, gms_marked=False, import_rtes=True, in_med=0):
        self.step.genStep('Adding BGP peer %s on the %s segment on the appliance %s.' % (peer_ip, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        new_peer_data = {
                            "self": peer_ip,
                            "enable": enable,
                            "export_map": export_map,
                            "gms_marked": gms_marked,
                            "hold": hold_timer,
                            "import_rtes": import_rtes,
                            "in_med": in_med,
                            "ka": keep_alive_timer,
                            "lcl_interface": local_interface,
                            "next_hop_self": next_hop_self,
                            "password": md5_passwd,
                            "remote_as": peer_asn,
                            "rtmap_inbound": rtmap_inbound,
                            "rtmap_outbound": rtmap_outbound,
                            "type": peer_type
                           }
        rest_data[peer_ip] = new_peer_data
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)



    def getBgpPeersStateOnSp(self, sp, segment='Default', peer_ips=None):
        """
        Gets the BGP peers state on the given ecorg appliance & on the given segment.
        :param sp:
        :param segment:
        :param peer_ips: list of peer ips to get the state, if this parameter is not passed, it will get the state of all the peers.

        :return peers_state:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_BGP_STATE % segment_id, sp)
        peers_state = []
        if 'neighbor' in list(rest_data.keys()):
            if peer_ips:
                self.step.genStep('Get the BGP peer "%s" state on the %s segment on the appliance %s.' % (peer_ips, segment, sp['name']))
                peers = [x for x in rest_data['neighbor']['neighborState'] if x['peer_ip'] in peer_ips]
            else:
                self.step.genStep('Get all the BGP peers state on the %s segment on the appliance %s.' % (segment, sp['name']))
                peers = [x for x in rest_data['neighbor']['neighborState']]
            peers_state = [x['peer_state_str'] for x in peers]
        return peers_state

    def addOspfInterface(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'), auth_key='', md5_pwd='', auth_type='None', comment='',
                         priority=1, transmit_delay=1, retransmit_interval=4, hello_interval=10, dead_interval=40, md5_key=0, admin_status=True):
        data = {
                "cost": cost,
                "area": area,
                "authKey": auth_key,
                "md5Password": md5_pwd,
                "authType": auth_type,
                "comment": comment,
                "priority": priority,
                "transmitDelay": transmit_delay,
                "retransmitInterval": retransmit_interval,
                "helloInterval": hello_interval,
                "deadInterval": dead_interval,
                "md5Key": md5_key,
                "adminStatus": admin_status
              }
        self.step.genStep('Configure OSPF interface "%s" on the %s segment on the appliance %s.' % (interface, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def getOspfNeighborsState(self, sp, segment='Default', neighbors=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            self.step.genStep('Get the neighbors "%s" state on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
            peers = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in peers]
        return neighbors_state

    def getWAN0OspfNeighborsState(self, sp, segment='Default', neighbors=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            self.step.genStep('Get the neighbors "%s" state on the %s segment on the appliance %s.' % (neighbors, segment, sp['name']))
            peers = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
            neighbors_state = [peers[0]['interfaceName'], peers[0]['oper_status']]
        return neighbors_state

    # def add_interface(self,iface, ip, rtr_id='rtr99',spa =None, lan_wan_side="lan", update_dep = {}):
    #     """
    #     :param spa:
    #     :param iface: interface name, lan1, lan2, blan0 ....
    #     :param ip:
    #     :param rtr_id:
    #     :param :lan_wan_side: create interface to lan or wan. default is lan.
    #     :param update_dep:{
    #     vrf:
    #     zone:
    #     label:
    #     fwmode:
    #     }
    #     :return:
    #     """
    #     if not spa:
    #         spa = self.sps[0]
    #     self.step.genStep("Add interface")
    #     dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
    #     logging.info("Dep data %s" % dep_data)
    #     for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
    #         if lan_wan_side in dep_ifaces["ifName"]:
    #             dep_data["modeIfs"].append(copy.deepcopy(dep_ifaces))
    #             dep_data["modeIfs"][-1]["devNum"] = rtr_id
    #             dep_data["modeIfs"][-1]["ifName"] = iface
    #             dep_data["modeIfs"][-1]["applianceIPs"][0]["ip"] = ip
    #             logging.info("Dep data going to post %s" % dep_data)
    #             #post data
    #             appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
    #             logging.info("Added %s interface" % iface)
    #             break
    #     else:
    #         logging.warning("Unable to find lan interface %s" % iface)
    #     if update_dep:
    #         self.update_deployment_profile_vrf(spa, label_update=True, interfaces=[iface], vrfs=[update_dep['vrf']],
    #                                    zones=[update_dep['zone']], labels = [update_dep['label']])
    #

    def add_interface(self,iface, ip, rtr_id='rtr99',spa =None, lan_wan_side="lan", wanNexthop=None, update_dep = {}):
        """
        :param spa:
        :param iface: interface name, lan1, lan2, blan0 ....
        :param ip:
        :param rtr_id:
        :param :lan_wan_side: create interface to lan or wan. default is lan.
        :param update_dep:{
        vrf:
        zone:
        label:
        fwmode:
        }
        :return:
        """
        if not spa:
            spa = self.sps[0]
        self.step.genStep("Add interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        logging.info("Dep data %s" % dep_data)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if lan_wan_side in dep_ifaces["ifName"]:
                dep_data["modeIfs"].append(copy.deepcopy(dep_ifaces))
                dep_data["modeIfs"][-1]["devNum"] = rtr_id
                dep_data["modeIfs"][-1]["ifName"] = iface
                dep_data["modeIfs"][-1]["applianceIPs"][0]["ip"] = ip
                if wanNexthop:
                    dep_data["modeIfs"][-1]["applianceIPs"][0]["wanNexthop"] = wanNexthop
                if lan_wan_side == 'wan':
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['wanSide'] = True
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['lanSide'] = False
                else:
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['wanSide'] = False
                    dep_data["modeIfs"][-1]['applianceIPs'][0]['lanSide'] = True
                logging.info("Dep data going to post %s" % dep_data)
                #post data
                appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                logging.info("Added %s interface" % iface)
                break
        else:
            logging.warning("Unable to find lan interface %s" % iface)
        if update_dep:
            self.update_deployment_profile_vrf(spa, label_update=True, interfaces=[iface], vrfs=[update_dep['vrf']],
                                       zones=[update_dep['zone']], labels = [update_dep['label']])
