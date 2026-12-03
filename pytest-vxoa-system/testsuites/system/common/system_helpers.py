from api.common.apmgm_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh
import session, subprocess
import lab_credentials
import logging
import pdb
import UpgradeAppliance
import appliancehelper
from appliancehelper import CliHelper
from api.cli.configurationcli import *
logger = logging.getLogger(__name__)
def createTunnel(tunnelName, remoteIP, mode):
    """ used to delete current tunnels and create a new one
        author ek
    """
    tun = ConfTunnels()
    #remove current tunnels
    try:
        web_data = tun.tb.data(columns=tun.el['table name'])
    except:
        logger.info('No tunnels to delete')
    
    while len(web_data):
        tun.tb.delete(row=0)
        logger.info('Handle if the alarm dialog is poped out.')
        time.sleep(2)
        dlgHandler = tun.be.icon(attr=tun.el['icon del_tunnel_depn']).is_displayed()
        if dlgHandler:
            logger.info('Click "Delete" and apply it.')
            tun.be.button(ui_name=tun.el['button del_dp_tun']).click(5)
            btn_apply = tun.be.button(ui_name=tun.el['button def_apply'])
            btn_apply.click()
            tun.waitWaitingDialogInvisiable()
        try:
            web_data = tun.tb.data(columns=tun.el['table name'])
        except:
            logger.info('No more tunnels to delete')
            break

    #Add back tunnels
    logger.info('Create a new tunnel.')
    btn_add = tun.be.button(ui_name=tun.el['button def_add_tunnel'])
    btn_add.click(1)
    tun.tb.set(value={tun.el['table name']:tunnelName, tun.el['table remote_ip']:remoteIP, tun.el['table mode']:mode})
    tun.tb.set(value={tun.el['table name']:tunnelName, tun.el['table admin_state']:'up'})

    logger.info("Click 'Apply' button.")
    tun.be.button(ui_name=tun.el['button def_apply']).click(3)

def createRoutePolicy(tunnelName):
    # Add the route policy
    logger.info("******** Appliance Route Policy Setup")
    route = Route()

    # delete existing rps 
    route.tb.delete()
        
    # add route policy rule with tunnelName
    route.be.button(ui_name=route.ens['button add_rule']).click()

    # Add Destination to policy
    route.tb.select(column=route.el["table hdr_dest"])
    acl_list = route.be.select(comment="Destination drop-down box", section=route.ens["section div_table"]).options
    route.tb.set(value={route.el["table hdr_dest"]:tunnelName})

    # apply the route policy rules
    route.be.button(ui_name=route.be.el["vxoa_conf_policy"]["button apply"]).click(1)

    # Verify apply was successful
    assert_true(route.be.text(ui_name=route.be.el["vxoa_conf_policy"]["text apply_success_msg"]).is_displayed())
    
    

def createAllWeInfos():
    testbed = unittest_globals.UnitTestGlobals.getTestbed()
    wes = testbed.WEs()[0]
    #we = []
    #we.append(wes[0]['mgmt_addr'])
    #we.append(wes[0]['login'])
    #we.append(wes[0]['password'])
    return wes

# host 0 for SP1 and 1 for SP2
def createAppShInfos(host):
    testbed = unittest_globals.UnitTestGlobals.getTestbed()
    #app_sh = testbed.SPs()[0]
    #app_sh = testbed.SPs()[1]
    app_sh = testbed.SPs()[host]
    return app_sh
    

def sendRemoteCmd(username, password, hostname, cmdLine):
    retVal = -1
    try:                                                            
        s = pxssh()
        s.login (hostname, username, password)
        s.sendline (cmdLine)   # run a command
        s.prompt()             # match the prompt
        retVal = s.before      # get everything before the prompt.
        s.logout()
    except pxssh.ExceptionPxssh as e:
        print("pxssh failed on login.")
        print(str(e))    
    return retVal    



def appliance_online_test(hostIP):
    pingIP = hostIP['mgmt_addr']
    pingRsp = 0
    cnt = 0
    logger.info('Wait 30 sec to test if online via ping')
    time.sleep(30)
    while cnt < 20 and pingRsp == 0:
        cnt += 1
        logger.info('Ping {0} attempt {1}'.format(pingIP, cnt))
        pingRsp = pingiNator(pingIP, '2')
        time.sleep(10)

    if pingRsp:
        stat = 'is'
    else:
        stat = 'NOT'
    logger.info('Appliance {0} {1} online'.format(pingIP, stat))
    time.sleep(10)
    return pingRsp        
    
    
def pingiNator(ipAddr, pingCnt):
    retVal = 0
    try:
        ping = subprocess.Popen(["ping", "-c", pingCnt, ipAddr],
               stdout = subprocess.PIPE, stderr = subprocess.PIPE)
    except 0:
        print('exception happened')

    pOut = ping.stdout.read()
    if((pOut.split(",")[2]) == ' 0% packet loss'):
       retVal = 1
    return retVal
    

def readRemoteFile(username, password, hostname, filename):
    retVal = -1
    try:                                                            
        s = pxssh()
        s.login (hostname, username, password)
        cmdLine = 'cat {0}'.format(filename)
        s.sendline (cmdLine)   # run a command
        s.prompt()             # match the prompt
        retVal = s.before      # get everything before the prompt.
        s.logout()
    except pxssh.ExceptionPxssh as e:
        print("pxssh failed on login.")
        print(str(e))    
    return retVal    

    
# compare SP image versions of form: <redacted-ip>_45678
def compare_versions(v1,v2): 
    c1=list(map(int,v1.split('_')[0].split('.')))
    c2=list(map(int,v2.split('_')[0].split('.')))
    return cmp(c1,c2)
        
def get_appliance_version(hostIP):
    # retrieve version with CLI command
    logging.info("Get image from appliance via CLI.")
    cliCmd = 'show version'
    spVer = 0
    try:
        sp_sess = ApplianceSession(hostIP)
        cliRet = sp_sess.execute(cliCmd)
        sp_sess.close()
        spVer = cliRet.split('\r\n')[2].rsplit(' ')[-1]
    except Exception as e:
        logging.info("Exception: %s" % e)
    return spVer        
    
def get_image(remote_host, username, passwd, image_version=None, excluded_ver=None, req_scp=False):
    try:
        s = pxssh(timeout=300)
        s.login(remote_host, username, passwd, login_timeout=30, original_prompt=r'-bash-3.2\$', auto_prompt_reset=False)
        s.PROMPT = r'-bash-3.2\$'
        if self.drive_data["image_series"][0] == 'releases':
            cmd_cd = "cd {0}/{1}/{2}".format(self.drive_data["image_folder"][0],self.drive_data["image_series"][0], self.imgVer)
        else:
            cmd_cd = "cd {0}/{1}".format(self.drive_data["image_folder"][0],self.drive_data["image_series"][0])
        #cmd_cd = "cd /home/share/builds/latest"
        s.sendline(cmd_cd)
        s.prompt()
        
        logging.info("Getting appliance image: %s" % image_version)
        if req_scp:
            sel_srv = GmsTestGlobals.getSelServer()
            cmd_scp_img = "scp -o StrictHostKeyChecking=no %s %s@%s:/root/Downloads/." % (image_version,sel_srv["login"],sel_srv['mgmt_addr'])
            logging.info("Wait for copying...")
            s.PROMPT = r'%s@%s\'s password:' % (sel_srv["login"],sel_srv['mgmt_addr'])
            s.sendline(cmd_scp_img)
            s.prompt()
            s.sendline(sel_srv["password"])
            s.PROMPT = r'-bash-3.2\$'
            s.prompt()
            s.logout()
            logging.info("Image is copied to %s" % sel_srv['mgmt_addr'])
        return image_version
    except ExceptionPxssh as e:
        print("pxssh failed on login.")
        print(str(e))

def update_image_cli(hostIP, imgFileName, img_rel_url):
    # Download image from image server to local/Selenium server
    logging.info("Image '{}' will be installed.".format(imgFileName))
    imgVer = imgFileName.split('-')[1]
    imgVer = imgVer.split('.i')[0]
    imgVer = imgVer.split('.z')[0]

    sp_sess = ApplianceSession(hostIP)
    
    #image boot next
    cliRet = sp_sess.execute('image boot next')
    time.sleep(5)
    
    # Upload and Install - image install
    # scp://username:password@hostname/path/filename
    # http://img-server/builds/releases/<redacted-ip>_48617/image-<redacted-ip>_48617.zip
    # http://<redacted-ip>/builds/releases/<redacted-ip>_47968/image-<redacted-ip>_47968.zip
    dlFile = '{0}{1}/{2}'.format(img_rel_url, imgVer, imgFileName)
    cliCmd = 'image install {}'.format(dlFile)
    cliRet = sp_sess.execute(cliCmd)
    # check if the image "in progress"
    if "in progress" in cliRet:
        logger.info('Download and Install in progress')
    
    logger.info('Wait 15 seconds to check if download is happening')
    time.sleep(5)

    cnt = 0
    while cnt < 10:
        time.sleep(10)
        cliRet = sp_sess.execute('show image status')
        cnt += 1    
        if not 'Downloading' in cliRet:
            if cnt > 0:
                logger.info('Download done')
            break
        else:
            logger.info('Download status check attempt {0}'.format(cnt))
    logger.info('Wait 25 seconds to check if install is happening')
    cnt = 0
    time.sleep(15)
    while cnt < 10:
        time.sleep(10)
        cliRet = sp_sess.execute('show image')
        cnt += 1    
        if not 'ERROR' in cliRet:
            if cnt > 0:
                logger.info('Install done')
            break
        else:
            logger.info('Install status check attempt {0}'.format(cnt))
    sp_sess.close()

def reboot_appliance_cli(hostIP, emptyDb):
    pingCtl = 0
    # reboot
    try:
        sp_sess = ApplianceSession(hostIP)
        cliRet = sp_sess.execute('image boot next')
        time.sleep(5)
        cliRet = sp_sess.execute('write mem')
        time.sleep(2)
        if emptyDb:
            logger.info("Write memory and reboot empty-db")
            cliRet = sp_sess.execute('reboot empty-db')
        else:
            logger.info("Write memory and reboot")
            cliRet = sp_sess.execute('reboot')
        sp_sess.close()
    except Exception as e:
        logger.info("Exception: %s" % e)

    pingCtl = appliance_online_test(hostIP)
    assert_true(pingCtl)
        
def load_config_file_cli(hostIP, remoteIP, fName):
    # hostIP is a SP appliance
    # remoteIP is the PC where the config file is located
    # fName is a cli command config file with write mem and reboot as last 2 lines
    try:
        logger.info("Load config file {0} from {1}".format(fName, remoteIP))
        cliCmds = readRemoteFile('root', lab_credentials.get('root_password'), remoteIP, fName)
        cliList = cliCmds.split('\r\n')
        sp_sess = ApplianceSession(hostIP)
        time.sleep(1)
        
        for cliCmd in cliList:
            time.sleep(1)
            cliRet = sp_sess.execute(cliCmd)

        sp_sess.close()
    except Exception as e:
        logger.info("Exception: %s" % e)
    pingCtl = appliance_online_test(hostIP)
    
# Deletes Route, Qos and Opt maps
# map = route, qos or opt  lower case
def deleteMap(sp_sess, map):
    maps = ['route', 'qos', 'opt']
    if not map in maps:
        logger.info("Policy {0} not supported".format(map))
        return
        
    rp = 'map1'
    cliCmd = 'show {0}-map'.format(map)
    cliRet = sp_sess.execute(cliCmd)
    logger.info("CLI returned {0}".format(cliRet))
    if not len(cliRet.strip()):
        return

    cliList = cliRet.split('\r\n')
    chars = set('-#:<.[')

    for line in cliList:
        if not len(line):
            continue
        #if any((c in chars) for c in s):
        if not any((c in chars) for c in line):
            iList = line.split()
            rp = iList[0]
    cliRet = sp_sess.execute('no {0}-map {1} ?'.format(map, rp))
    cliList = cliRet.split('\r\n')
    
    for line in cliList:
        if not len(line):
            continue
        if not any((c in chars) for c in line):
            iList = line.split()
            pri = iList[0]
            if pri != '65535':
                cliCmd = 'no {0}-map {1} {2}'.format(map, rp, int(pri))
                logger.info("CLI commad: {0}".format(cliCmd))
                cliRet = sp_sess.execute(cliCmd)


def _testUser(hostIp, username, passwd):
    s = pxssh(timeout=60)
    logger.info("Login to: {0} as: {1}".format(hostIp, username))
    try:    
        s.login(hostIp, username, passwd, login_timeout=30, original_prompt=r'> ', auto_prompt_reset=False)
        #s.login(hostIp, username, passwd, login_timeout=300)
        #s.PROMPT = r'> '
        s.PROMPT = r'# '
        s.sendline ('en')
        s.prompt()
        s.sendline ('conf t')
        s.prompt()
        s.sendline ('show whoami')
        s.prompt()
        retVal = s.before
        tmp = s.after
        s.close()
    except: #  pxssh.ExceptionPxssh, e
        logger.info("pxssh failed on login.")
        #print str(e)    
        
    return retVal


def cli_commander(hostIP, cliCmd):
    cliRet = 0
    # reboot
    try:
        sp_sess = ApplianceSession(hostIP)
        time.sleep(1)
        logger.info("CLI Command: {0} to: {1}".format(cliCmd, hostIP))
        cliRet = sp_sess.execute(cliCmd)
        time.sleep(1)
        sp_sess.close()
        logger.info("CLI Cmd Return: {0}".format(cliRet))
    except Exception as e:
        logger.info("Exception: %s" % e)

    return cliRet

def cli_commands(hostIP, cliCmdList):
    cliRet = 0
    # reboot
    try:
        sp_sess = ApplianceSession(hostIP)
        time.sleep(1)
        for cliCmd in cliCmdList:
            logger.info("CLI Command: {0}".format(cliCmd))
            cliRet = sp_sess.execute(cliCmd)
            time.sleep(1)
        sp_sess.close()
    except Exception as e:
        logger.info("Exception: %s" % e)

    return cliRet    

class FlowsHelpers(object):
    """
    author: yizhang
    """
    def verifyTunnelUp(self, tunnel, loops=24, interval=10, other_app='no'):
        # Below variables should be defined in test case
        # self.spsessions[0], self.spsessions[1]: sessions of appliance A, B
        self.step.genInfo("Verify tunnel %s is up." % tunnel)
        spsession = self.spsessions[0] if other_app == 'no' else self.spsessions[1]
        for i in range(loops):
            state = spsession.execute("show interfaces tunnel %s summary" % tunnel)
            if "Up - " in state:
                return True
            time.sleep(interval)
        return False
    
    def getFlows(self, columns=None, other_app='no', ports=[]):
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27), 
        if len(ports) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[27] not in ['Error', 'None', ''] and x[3] not in "https"]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[27] not in ['Error', 'None', ''] and (str(x[10]) in ports or str(x[17]) in ports)]
        for flow in flows: flow[3] = flow[3].lower() # Convert Application values to lower case
        for i in range(len(flows)):
            flows[i] = [str(x) for x in flows[i]]
        flows.sort(key=lambda x: x[1], reverse=True) # Sort by flow occurence time, from latest to oldest
        if isinstance(columns, list):
            flows = selColumns(flows, columns)
        return flows

    def verifyFlowsCount(self, expected, loops=10, interval=10, other_app='no', ports=[]):
        # Verify Flows count is consistent with "expected"(expected number) in specified loops.
        # In every loop, print the current flows
        # Below variables should be defined in test case
        # self.other_app: 'no' - current appliance, 'yes' - another appliance
        # return self.flows: get flows that satisfy with the expected count
        for i in range(loops):
            self.flows = [x for x in self.getFlows([3,9,16,27], other_app, ports=ports) if x[-1] != 'Deleted']
            self.step.genInfo("---------Loop %s: %s." % (i+1,self.flows))
            if len(self.flows) == expected:
                return True
            time.sleep(interval)
        return False
    
    def verifyFlows(self, init_count, sent_count, interval=5, loops=10, ports=[]):
        # Send flows, verify tunnels are up, also verify flows are transmitted in the correct tunnels
        # Below functions should be defined in test case
        # self.sendFlows: send flows between TGs
        # self.abortFlows: abort flows between TGs
        # Below variables should be defined in test case
        # self.expFlows: expected flows on appliances[[[(sp1)app, dpip1, dpip2, tunnelx], [...]...], [[(sp2)app, dpip1, dpip2, tunnelx], []...]]
        self.sendFlows(interval)
        self.step.genStep("Verify correct tunnels are generated automatically and up.")
        for i, other_app in enumerate(['no', 'yes']):
            for flow in self.expFlows[i]:
                self.verifyTunnelUp(flow[3], other_app=other_app)
        for j in range(loops):
            retVal = 0
            for i, other_app in enumerate(['no', 'yes']):
                self.step.genStep("Check flows on app%s, verify expected flows are generated(count: %s): %s." % (i, sent_count, self.expFlows[i]))
                assert_true(self.verifyFlowsCount(expected=sent_count, loops=20, interval=15, other_app=other_app, ports=ports))
                actFlows = self.flows
                if assertRecordsEqual(actFlows, self.expFlows[i]):
                    self.step.genInfo("Flows are expected.")
                    retVal = retVal + 1
            # If retVal == 2, that means flows on both appliances are expected
            if retVal != 2:
                self.step.genInfo("Flows are not expected, re-generate the flows(init count: %s)." % init_count)
                self.abortFlows()

                for xx in range(20):
                    self.spsessions[0].execute("active-flows reset-all")
                    self.spsessions[1].execute("active-flows reset-all")
                    time.sleep(2)
                    if self.verifyFlowsCount(expected=init_count, loops=1, interval=15, other_app="no", ports=ports) and \
                        self.verifyFlowsCount(expected=init_count, loops=1, interval=15, other_app="yes", ports=ports) :
                        break;

                assert_true(self.verifyFlowsCount(expected=init_count, loops=2, interval=15, other_app="no", ports=ports))
                assert_true(self.verifyFlowsCount(expected=init_count, loops=2, interval=15, other_app="yes", ports=ports))
                self.sendFlows(interval)
            else: break
        return retVal == 2
    
    def getFlowDetailRest(self, col=17, val='2401', other_app='no',tunnel=None):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        if tunnel is not None:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]).lower() == val.lower() and tunnel in x]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]).lower() == val.lower()]

        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        #self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def getFlowDetailRestByColumns(self, columns={17:'2401'}, other_app='no'):
        # Get flow details via Rest URL.
        # columns: {column number:sr(matched value), column number:str(matched value)}
        # matched value should be string
        # Return: a dict, flow details
        flows = applianceGet(RestURL.FLOWS, other_app)['flows']
        self.step.genInfo("Flow info: %s" % flows)
        for key in columns:
            flows = [x for x in flows if str(x[key]).lower() == str(columns[key]).lower()]

        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        # self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def getFlowDetailRestByIPOthers(self, col=17, val='2401', col2=0, val2='', ips= [], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = []
        if val2 == '' and col2 == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]) == val and (str(x[9]) in ips and str(x[16]) in ips)]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]) == val and (str(x[9]) in ips and str(x[16]) in ips) and val2.lower() in str(x[col2]).lower()]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def getFlowDetailRestWithSP(self, col=17, val='2401', sps = None):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)['flows'] if str(x[col]).lower() == val.lower()]
        details = {}
        for flow in flows:
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sps)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def upgradeImage(self, ver, url=None):
        # Upgrade appliance with a specific version or branch
        # Below variables should be defined in test case
        # self.spsessions[0]: sp1 session
        if url:
            image = ver
            image_url = url
        else:
            image = appliancehelper.getLatestImageVersion(ver)
            image_url = "http://mi3/builds/latest/image-%s.img" % image
        self.step.genInfo("Install image: %s." % image)
        UpgradeAppliance.upgrade_func(self.spsessions[0], image, image_url)
        self.step.genInfo("Wait for 60 seconds.")
        time.sleep(60)
        self.spsessions[0] = ApplianceSession(ApMgmGlobals.getAppliance())
        getPartitions(self.spsessions[0])
    
    def recSysResources(self, spsessions):
        # Record system resources and ensure normal operation from both ends
        # Do this after each configuration
        self.step.genStep("Record system resources and ensure normal operation.")
        for sess in spsessions:
            applianceCliToShell(sess)
            sess.execute("vmstat")
            applianceShellToCli(sess)

    def deleteSubInterfaces(self, spsessions, sys_mode):
        # Clear all sub interfaces
        # e.g. no interface bvi0:1
        self.step.genStep("Delete all sub-interfaces.")
        sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        for i,sess in enumerate(spsessions):
            if sys_mode == 'router-inline':
                cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
                list(map(lambda x: sess.execute('no system router rtr%s' % x), list(range(1,5))))
                list(map(lambda x: sess.execute(x), cmds))
            elif sys_mode == 'bridge':
                response = sess.execute("show interfaces bvi0")
                ints = re.findall(r"alias: '(.*)'", response)
                for sub_int in ints:
                    sess.execute("no interface %s" % sub_int)
            sess.execute('write memory')
        time.sleep(15)
    
    def createSubInterfaces(self, spsessions, max_num, sys_mode):
        # Create sub interfaces on both ends
        # e.g. interface bvi0:1 ip address <redacted-ip> /24 nexthop <redacted-ip>
        # return [[ipa1, ipa2, ipa3, ...], [ipb1, ipb2, ipb3, ...]]
        self.deleteSubInterfaces(spsessions, sys_mode)
        self.step.genStep("Create max interfaces on both appliances.")
        interfaces = []
        for sess in spsessions:
            if sys_mode == 'router-inline':
                self.step.genStep('Configure inline-router mode interface labels')
                response = sess.execute("show interfaces wan0")
                def_router = ConfigurationCli().getDefaultRouter(sess)
            elif sys_mode == 'bridge':
                self.step.genStep('Configure bridge mode interface labels')
                response = sess.execute("show interfaces bvi0")
            ip = CliHelper.getApplianceIP(sess)
            ips = [ip]
            prefix = re.findall(r'.*\.', ip)[0]
            suffix = int(re.findall(r'\d+$', ip)[0])
            nh = "%s1" % prefix
            i = 1
            while i <= max_num:
                suffix = suffix + 1
                int_ip = "%s%s" % (prefix, suffix)
                ips.append(int_ip)
                if sys_mode == 'router-inline':
                    sess.execute("system router %s ip %s /24 nexthop %s" % (def_router, int_ip, nh))
                elif sys_mode == 'bridge':
                    sess.execute("interface bvi0:%s ip address %s /24 nexthop %s" % (i, int_ip, nh))
                i += 1
            interfaces.append(ips)
        self.step.genInfo("Following interfaces are created: %s." % interfaces)
        self.recSysResources(spsessions)
        return interfaces
    
    def genIpPairs(self, interfaces):
        # Generate maximum local/remote ip pairs for tunnel creation
        # Especially, each interface ip should be defined for local or remote ip
        # return [[[ipa1, ipb1], [ipa2, ipb2], ...], [[ipb1, ipa1], [ipb2, ipa2], ...]]
        int_pairs = []
        i = 0
        for num in range(len(interfaces[0])):
            int_pairs.append([interfaces[0][num], interfaces[1][num]])
            i = i + 1
            if i >= self.max_tun: return int_pairs
        for num0 in range(len(interfaces[0])):
            for num1 in range(len(interfaces[1])):
                if num0 == num1: continue
                int_pairs.append([interfaces[0][num0], interfaces[1][num1]])
                i = i + 1
                if i >= self.max_tun: return int_pairs
    
    def createTunnels(self, spsessions, interfaces):
        # Create maximum tunnels on both ends
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up
        self.step.genStep("Use CLI to create max tunnels using the interfaces.")
        tunnel_names = []
        int_pairs = self.genIpPairs(interfaces)
        for i,sess in enumerate(spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            names = []
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
                names.append(tunnel_name)
                sess.execute("interface tunnel %s create %s %s" % (tunnel_name, local_ip, remote_ip))
                sess.execute("interface tunnel %s admin up" % tunnel_name)
            tunnel_names.append(names)
        self.recSysResources(spsessions)
        return tunnel_names
    
    def verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - ")
                count2 = response.count("passThrough_")
                if passthroughinclude:
                    count = count1
                    logging.info("%s tunnels are created and up/active." % count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count >= max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")
        
    def createRoutePolicies(self, spsessions, max_tun, tunnels, ports):
        # Create a route policy entry for specific port matching with an individual tunnel
        # e.g. route-map map1 1 match protocol tcp any any any 30001
        list(map(lambda x: deleteRoutePolicies(x), spsessions))
        self.step.genStep("Create a route map entry for each tunnel on spa using CLI. (map each port to each tunnel)")
        prios = list(range(1, max_tun+1))
        for i, sess in enumerate(spsessions):
            for j in range(len(tunnels[i])):
                if i == 0:
                    cmd = "route-map map1 %s match protocol tcp any any any %s" % (prios[j], ports[j])
                else:
                    cmd = "route-map map1 %s match protocol tcp any any %s any" % (prios[j], ports[j])
                sess.execute(cmd)
                sess.execute("route-map map1 %s set tunnel %s" % (prios[j], self.tunnels[i][j]))
        self.recSysResources(spsessions)
    
    def verifyRoutePoliciesCount(self, spsessions, max_tun):
        # Verify route policies are created
        # The number of tunnels sub string "_to_" should be equal to the number of route policies
        self.step.genStep("Verify route policies with tunnels are created.")
        for sess in spsessions:
            response = sess.execute("show route-map map1")
            count = response.count("_to_")
            self.step.genInfo("Verify %s route policies with tunnels are created." % max_tun)
            assert_equal(count, max_tun)
    
class DhcpHelpers(object):
    """
    author: yizhang
    """
    def enableDHCP(self, spsession, sp, interface):
        """
        Enable DHCP for specific interface
        spsession: appliance session
        sp: appliance node info
        interface: wan0/wan1/etc...
        """
        # add route for mgmt0 for keep connection after ip route changed by dhcp client
        gateway_mgmt0 = self.getGatewayOnAppliance(spsession)
        spsession.execute('ip default-gateway %s mgmt0' % gateway_mgmt0)

        script = sp['init_script'].split('\r\n')
        create_cmd = [x for x in script if 'system router' in x and interface in x][0]
        name = create_cmd.split()[2]
        spsession.execute('no system router %s' % name)
        spsession.execute(create_cmd)
        # spsession.execute('system router %s dhcp vlan 0 inbound-max-bw 0' % name)
        # isSecurityModeCfg = filter(lambda x: name in x and 'security-mode' in x, script)
        # if isSecurityModeCfg:
        #     opt_value = re.findall(r'security-mode (\d+)', isSecurityModeCfg[0])[0]
        #     spsession.execute('system router %s dhcp vlan 0 security-mode %s' % (name, opt_value))
        spsession.execute('system router %s dhcp vlan 0 outbound-max-bw 2000' % name)
        isLabelCfg = [x for x in script if name in x and 'label' in x]
        if isLabelCfg:
            label = re.findall(r'label (\d+)', isLabelCfg[0])[0]
            spsession.execute('system router %s dhcp vlan 0 label %s' % (name, label))
        # spsession.execute('write memory')

    def enableDHCPWithSecurityMode(self, spsession, sp, interface, vlan_id, security_mode):
        """
        Enable DHCP for specific interface
        spsession: appliance session
        sp: appliance node info
        interface: wan0/wan1/etc...
        """
        # add route for mgmt0 for keep connection after ip route changed by dhcp client
        gateway_mgmt0 = self.getGatewayOnAppliance(spsession)
        spsession.execute('ip default-gateway %s mgmt0' % gateway_mgmt0)

        script = sp['init_script'].split('\r\n')
        create_cmd = [x for x in script if 'system router' in x and interface in x][0]
        name = create_cmd.split()[2]
        spsession.execute('no system router %s' % name)
        spsession.execute(create_cmd)
        spsession.execute('system router %s dhcp vlan 0 security-mode %s' % (name, security_mode))
        spsession.execute('system router %s dhcp vlan 0 outbound-max-bw 2000' % name)
        if vlan_id != 0:
            spsession.execute('system router %s dhcp vlan %s security-mode %s' % (name, vlan_id, security_mode))
            spsession.execute('system router %s dhcp vlan %s outbound-max-bw 2000' % (name, vlan_id))

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def assignStaticIpForInterface(self, spsessions, sps, ip, interface):
        """
        Assign static ip address for specific interface, previous network configuration should be static ip
        spsession: appliance session
        sp: appliance node info
        interface: wan0/wan1/etc...
        """
        script = sps['init_script'].split('\r\n')
        create_cmd = [x for x in script if 'system router' in x and interface in x][0]

        name = create_cmd.split()[2]

        orig_ip = re.findall(r'ip ([0-9.]+)', [x for x in script if name in x and 'ip' in x][0])[0]

        create_cmds = [x for x in script if 'system router' in x and name in x]
        spsessions.execute('no system router %s' % name)
        #Replace old ip address with new ip address
        create_cmds_new = [cmd.replace(orig_ip, ip) for cmd in create_cmds]

        list(map(lambda x: spsessions.execute(x), create_cmds_new))
        spsessions.execute('write memory')

    def verifyIpInTunnels(self, spsession, ip):
        """
        Verify tunnels used the specified ip address
        spsession: appliance session
        ip: Specified ip address
        """
        self.step.genStep("Verify the specified ip address in tunnels.")
        response = spsession.execute("show tunnel")
        count = response.count(ip)
        assert_true(count, "Expected ip address is not in tunnels.")

    def getDhcpConfigurationFromIp(self, ip, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')), router=""):
        """
        Generate dhcp configuration by the specified ip address
        ip: Specified ip address
        """
        dhcpConfiguration = {}
        threeFieldsIp = '.'.join(re.split(r'\.', ip)[0:3])
        dhcpConfiguration['dhcp_subnet'] = threeFieldsIp + ".0"
        dhcpConfiguration['dhcp_netmask'] = ("255.255.255.0")
        dhcpConfiguration['dhcp_range_from'] = threeFieldsIp + ".%d" % startIp
        dhcpConfiguration['dhcp_range_to'] = threeFieldsIp + ".%d" % endIp
        dhcpConfiguration['dhcp_subnet_mask'] = ("255.255.255.0")
        dhcpConfiguration['dhcp_boardcast'] = threeFieldsIp + ".255"
        if router == "":
            dhcpConfiguration['dhcp_router'] = threeFieldsIp + ".1"
        else:
            dhcpConfiguration['dhcp_router'] = router
        dhcpConfiguration['dhcp_dns'] = dns
        dhcpConfiguration['dhcp_ntp'] = ntp
        dhcpConfiguration['dhcp_default_lease_time'] = "300"
        dhcpConfiguration['dhcp_max_lease_time'] = "300"
        return dhcpConfiguration

    def getInterfaceIp(self, interfaceName="eth1", session=None):
        ip_content = session.execute("ifconfig %s" % interfaceName)
        ips = re.findall(r'([0-9]+.[0-9]+.[0-9]+.[0-9]+)', ip_content)
        self.step.genInfo(ip_content)
        for ip in ips:
            if "255" not in ip:
                return ip
        return ""

    def getDefaultRoute(self, session):
        session.execute_async("ip route")
        while True:
            res = session.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)
        routelist = res.splitlines()
        default_routelist = [x for x in routelist if 'default via' in x]
        return default_routelist

    def setDefaultRoute(self, session, defaultRoute=[]):
        list(map(lambda x: session.execute("ip route del %s" % x), self.getDefaultRoute(session)))
        list(map(lambda x: session.execute("ip route add %s" % x), defaultRoute))

    def addRouteForAppliance(self, tgsession = None, spsesssion = None, gateway = ""):
        response = tgsession.execute("who")
        ips = re.findall(r'\(([0-9.]+)\)', response)
        for ip in list(set(ips)):
            response = spsesssion.execute("ip route %s /32 %s mgmt0" % (ip, gateway))
            self.step.genInfo("Add route for %s" % ip)

    def addRouteForTg(self, tgsession=None, gateway=""):
        response = tgsession.execute("who")
        ips = re.findall(r'\(([0-9.]+)\)', response)
        for ip in list(set(ips)):
            response = tgsession.execute("ip route add %s/32 via %s" % (ip, gateway))
            self.step.genInfo("Add route for %s" % ip)

    def getGateway(self, tgsession=None):
        response = tgsession.execute("ip route | grep 'default via'")
        ip = ""
        iplist = re.findall(r'default via ([0-9.]+) dev eth0', response)
        if len(iplist) > 0:
            ip = iplist[0]
        else:
            ip = self.getInterfaceIp(interfaceName="eth0", session=tgsession)
        return ip

    def getGatewayOnAppliance(self, spsession=None):
        route_lines = spsession.execute("show ip route").splitlines()
        for route in route_lines:
            if route.startswith("default") and "mgmt0" in route:
                fields = route.split()
                return fields[2]
        return ""


class ChangeApplianceModeHelpers(object):
    """
    author: ytan
    Change testbed mode
    1. on tg, please copy/modify related interface network file to /root/network_backup/inline and /root/network_backup/bridge
    2. Save related appliance mode information in root/network_backup/inline and /root/network_backup/bridge, name with appliance.txt
    3. bridge to inline: no need to reboot
    """
    def changeApplianceTo(self, spsession=None, tgsession=None, dest_mode="inline"):
        self.step.genInfo("Get file content and execute for appliance")
        output = tgsession.execute("cat /root/network_backup/%s/appliance.txt" % dest_mode)
        lines = output.splitlines()
        for line in lines:
            spsession.execute(line)
        spsession.execute("wr m", timeout=100)
        spsession.execute("reboot noconfirm", timeout=100)

        self.step.genInfo("Change network on tg")
        tgsession.execute("yes | cp -rf /root/network_backup/%s/*eth* /etc/sysconfig/network-scripts/" % dest_mode)
        tgsession.execute("service network restart")
