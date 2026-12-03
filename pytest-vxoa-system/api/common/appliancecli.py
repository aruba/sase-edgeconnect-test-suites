import re
import time
import logging
import session
import os
from session import Appliance, Win_Command
from api.common.globals import GmsTestGlobals,ApMgmGlobals
from api.common.utils import printCliError,compareVersion
from api.common.portalrestsession import *
import sys


class ApplianceSession(Appliance):
    def __init__(self, session, logfile=None, user=None, password=None, ssh_private_key=None):
        Appliance.__init__(self, session=session,logfile=logfile, user=user, password=password, ssh_private_key=ssh_private_key)
        if ApMgmGlobals.APPLIANCEVERSION:
            logging.info('Appliance version is: ' + ApMgmGlobals.APPLIANCEVERSION)
    
    def execute(self, cmd, timeout=30):
        #logging.info(f"*****[CLI EXECUTE]: Appliance: {self.session['name']} | Command: {cmd}")
        response = super(ApplianceSession, self).execute(cmd, timeout)
        #logging.info(f"*****[CLI RESPONSE]: Appliance: {self.session['name']} | Response: {response}")
        return response


class WinSession(Win_Command):
    def __init__(self, session, logfile=None, user=None, password=None, ssh_private_key=None):
        Win_Command.__init__(self, session=session, logfile=logfile, user=user, password=password, ssh_private_key=ssh_private_key)

    def execute(self, cmd, timeout=10):
        logging.info("*****Execute Windows command: %s" % cmd)
        response = None
        response_len = 0
        self.sendline(cmd + "\r")
        while self.prompt(timeout):
            if len(self.before) > response_len:
                response_len = len(self.before)
                response = self.before

        if (response.startswith(cmd)):
            response = response[len(cmd):]
        # remove leading and trailing newlines
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        response = ansi_escape.sub('', response)
        response = response.strip()
        logging.info("     Response: %s." % response)
        return response

def genAppAlarm(spsession, operation):
    """
    Generate a appliance alarm.
    spsession: session connected to appliance
    operation: "add" for Generating a new alarm, and "remove" for removing the alarm.
    Return: the tunnel name
    """
    cmd_result = spsession.execute("show tunnel summary")
    cmd_result_slice = cmd_result.split("\r\n")
    logging.info(cmd_result_slice)
    for i in range(0,len(cmd_result_slice)):
        tunnel_info = re.match(r'(^\w.*\S)\s{,}(up|down)\s{,}(Up|Down)',cmd_result_slice[i])
        if tunnel_info==None: continue
        if operation == "add" and tunnel_info.group(2) == "up":
            spsession.execute("int tunnel " + tunnel_info.group(1) + " admin down")
            break
        elif operation == "remove" and tunnel_info.group(2) == "down":
            spsession.execute("int tunnel " + tunnel_info.group(1) + " admin up")
            break
        else:
            pass
    logging.info(spsession.execute("show tunnel summary"))
    return tunnel_info.group(1)

def changeAppliancesName(spsession, name):
    """
    Change appliance's name
    spsession: session connected to appliance
    name: appliance's name.
    """
    spsession.execute("hostname" + " " + name)
    spsession.close()

def getApplianceVersion(spsession, ret='simple'):
    """
    Get appliance's version
    spsession: session connected to appliance
    ret: return format of appliance's version.
        'full': '<redacted-ip>_61945'
        'simple': '8.1'
        'first_3d_str': '8.1.3'
        'first_3d_int': 813
        'first_4d_int': 8130
    """
    # Get version from the line 'VXOA <redacted-ip>_61945'
    sp_version = ''
    for num in range(1, 10):
        sp_version = spsession.execute("show version concise", timeout=60)
        #sp_version=sp_version.decode('utf-8')
        logging.info(type(sp_version))
        version = re.findall(r'[0-9._]+', sp_version, re.M)
        if version:
            break
        else:
            time.sleep(10)
    version = re.findall(r'[0-9._]+', sp_version, re.M)[0]
    logging.info("VXOA Version: %s" % version)
    if ret=='first_3d_str':
        return '.'.join(re.split(r'\.|_', version)[:3])
    elif ret=='first_4d_str':
        return '.'.join(re.split(r'\.|_', version)[:4])
    elif ret=='first_3d_int':
        return int(''.join(re.split(r'\.|_', version)[:3]))
    elif ret=='first_4d_int':
        return int(''.join(re.split(r'\.|_', version)[:4]))
    elif ret=='simple':
        return '.'.join(re.split(r'\.|_', version)[:2])
    else:
        return version

def compareApplianceVersion(spsession, comVer):
    """
    Compare the current appliance version with the given version
    spsession: session connected to appliance
    return: True, current version >=(beyond or equal to) given version
            False, current version <(previous to) given version
    """
    sp_version = ''
    for num in range(1, 10):
        sp_version = spsession.execute("show version concise", timeout=60)
        logging.info(sp_version)
        #sp_version = sp_version.decode('utf-8')
        curVer = re.findall(r'[0-9._]+', sp_version, re.M)
        if curVer:
            break
        else:
            time.sleep(10)
    curVer = curVer[0]
    return compareVersion(curVer, comVer)

    
def configSubnetsSharing(spsession, status="enable"):
    spsession.execute("system auto-subnet %s" % status)
    # spsession.execute("write memory")
    time.sleep(5)

def configLocalSubnetsSharing(spsession, status="enable", side='both'):
    sp_ver = getApplianceVersion(spsession, "first_3d_int")
    #  Trunk when sp_ver == 0
    if sp_ver >= 814 or sp_ver == 0:
        if side in ['lan', 'both']:
            spsession.execute("system auto-subnet add-local-lan %s" % status)
        if side in ['wan', 'both']:
            spsession.execute("system auto-subnet add-local-wan %s" % status)
    else:
        spsession.execute("system auto-subnet add-local %s" % status)
    # spsession.execute("write memory")

def getWCCPInfo(spsession):
    """
    Get wccpinformation from appliance cli
    spsession: session connected to appliance
    return: a dict of wccp data
    """
    wccp_adv = {}
    wccp_table = []
    response = spsession.execute("show wccp configured")
    logging.info("'show wccp configured' output is:\n %s" % response)
    items = response.split('\n')
    items.pop(0)
    for item in items:
        item = item.split(':')
        if len(item) == 2:
            header = item[0].strip()
            value = item[1].strip()
            wccp_adv[header] = value
        else:
            if re.findall(r'\d+\.', item[0].strip()):
                wccp_adv[header] += '\n' + item[0].strip()
    if wccp_adv:
        headers = ['Service Identifier', 'Admin State', 'Router IP address', 'Protocol', 'Interface', 'Compatibility Mode', 'Forwarding Method']
        list(map(lambda x: wccp_table.append(wccp_adv[x]), headers))
    logging.info("Table data: %s, Advanced settings: %s" % (wccp_table, wccp_adv))
    return [wccp_table, wccp_adv]

def getTunnelInfo(spsession, tunnel=None):
    """
    Get Tunnel information from appliance cli
    spsession: session connected to appliance
    return: a dict of tunnel data
    """
    if tunnel is not None:
        cmd = "show tunnel %s" % tunnel
    else:
        cmd = "show tunnel"
    spsession.execute("no cli session paging enable")
    response = spsession.execute(cmd)
    tunnel = {}
    if not re.findall(r'Tunnel(.*)state', response):
        return tunnel    
    tunnel['name'] = re.findall(r'Tunnel(.*)state', response)[0].strip()
    tunnel['name'] = str.split(tunnel['name'],"(")[0]
    response = response.split('\n')
    for item in response:
        items = item.split(':')
        if len(items) == 2 and items[0].strip() not in list(tunnel.keys()): 
            tunnel[items[0].strip()] = items[1].strip()
        else: continue
    logging.info("Tunnel %s info: \n%s" % (tunnel['name'], tunnel))
    return tunnel

def resetTunnel(spsessions=None, sps=None):
    """
    Reset tunnel - delete old tunnel and set up a new, valid one
    sps: dict of appliance configurations
    spesessions: sessions connected to appliances
    """
    sps = GmsTestGlobals.getTestbed().SPs() if sps==None else sps
    spsessions = [ApplianceSession(x) for x in sps] if spsessions==None else spsessions
    deleteTunnel(spsessions,wait_time=10)
    #time.sleep(3)
    for i,spsession in enumerate(spsessions):
        script = sps[i]['init_script']
        lines = script.split('\n')
        for line in lines:
            line = line.strip('\r')
            if 'interface tunnel' in line:
                logging.info("Execute command: %s." % line)
                spsession.execute(line)
        spsession.execute('write memory')

def deleteTunnel(spsessions, wait_time=5):
    """
    Delete tunnel(s)
    spsessions: sessions connected to appliances
    """
    for spsession in spsessions:
        response = spsession.execute("show tunnel summary").split('\r\n')
        for res in response[2:]:
            # Skip the separator line
            data = res.split()
            if data[1] != '-----':
                printCliError(spsession.execute("no interface tunnel %s" % data[0]))
        spsession.execute('write memory')
    logging.info("Wait a few seconds to avoid error '% Tunnel still exists in tunneld.' when try to create new tunnel")
    time.sleep(wait_time)

def getSystemInfo(spsession):
    """
    Get system information from appliance cli
    spsession: session connected to appliance
    return: a dict of system info
    """
    response = spsession.execute("show system", timeout=120)
    response = response.split('\n')
    system_info = {}
    for item in response:
        items = item.split(':')
        if len(items) == 2: system_info[items[0].strip()] = items[1].strip()
        else: continue
    return system_info
    
def getSystemMode(spsession):
    """
    Get System Mode from appliance cli
    spsession: session connected to appliance
    return: a string of system mode
    """
    response = spsession.execute("show system")
    mode = re.findall(r'System Mode:\s*([\w-]*)', response)[0]
    sys_name = re.findall(r'System Name:\s*([\w-]*)', response)[0]
    logging.info("%s system mode is: %s" % (sys_name, mode))
    return mode

def parseSNMPKey(spsession, key_type, key):
    """
    Parse snmpkey with command /usr/bin/snmpkeys
    key_type: MD5/SHA1
    key: password phrase
    return: the parsed key
    """
    if not key:
        return key
    if key_type == 'MD5':
        response = spsession.execute("/usr/bin/snmpkeys -t md5 -p %s" % key)
    elif key_type == 'SHA1':
        response = spsession.execute("/usr/bin/snmpkeys -t sha -p %s" % key)
    return response

def setSystemMode(spsession, mode, second_ip=None,bonding='disable'):
    """
    Set system mode via CLI
    spsession: session connected to appliance
    mode: 'bridge'/'router'/'server'
    second_ip: [ip,mask,nexthop]
    bonding: enabled/disable
    """
    response = getSystemInfo(spsession)
    bonding_match = {'enable':'yes','disable':'no'}
    reboot = False
    if bonding_match[bonding] != response['Bonding Enabled']:
        bonding_return = spsession.execute("system bonding %s" % bonding)
        if re.findall(r'%', bonding_return):
            return False
        reboot = True
    if mode == 'server':
        mode_return = spsession.execute("system mode server")
    elif mode == 'bridge' or mode == 'router':
        tb_para = GmsTestGlobals().getTestbed().testbed['parameters']
        if re.findall(r'a$', response['System Name'], re.I): 
            app_num = '1'
        elif re.findall(r'b$', response['System Name'], re.I): 
            app_num = '2'
        elif re.findall(r'c$', response['System Name'], re.I):
            app_num = '3'
        elif re.findall(r'd$', response['System Name'], re.I):
            app_num = '4'
        elif re.findall(r'e$', response['System Name'], re.I):
            app_num = '5'
        else:
            logging.info("Fail to identify the current appliance '%s', existing..." % response['System Name'])
            return False
        ip = tb_para["SP"+app_num+"_APPIP"].strip()
        nexthop = tb_para["WANEM_DPIP"+app_num].strip()
        if second_ip:
            mode_return = spsession.execute("system mode {} ip {} /24 nexthop {} second-ip {} /{} second-nexthop {}".format(mode,ip,nexthop,second_ip[0],second_ip[1],second_ip[2]))
        else:
            mode_return = spsession.execute("system mode {} ip {} /24 nexthop {}".format(mode,ip,nexthop))
    else:
        logging.info("Wrong mode '%s', exiting..." % mode)
        return False
    if re.findall(r'%', mode_return):
        return False
    if reboot or re.findall(r'reboot', mode_return, re.I):
        spsession.execute("reboot")
        spsession.sendline("yes")
        session.waitForAppliancesToReboot([spsession])
        logging.info("Wait for a few seconds...")
        time.sleep(120)
    return True


def get_api_key():
    PORTALENG_API_TOKEN = os.environ.get("PORTALENG_API_TOKEN", "")
    if not PORTALENG_API_TOKEN:
        logger.error("PORTALENG_API_TOKEN is not set in environment variable.")
        sys.exit(1)
    return PORTALENG_API_TOKEN
    # pythonpath = os.environ.get("PYTHONPATH", "")
    # toolspath = next(
    #     (path for path in pythonpath.split(":") if
    #      "pytest-tools-lib" in path or "/test_tools" in path or ("/tools" in path and "selenium" not in path)),
    #     None
    # )
    #
    # if toolspath is None:
    #     logger.error("toolspath is empty. please check the pythonpath")
    #     sys.exit(1)
    #
    # file_name = os.path.join(toolspath, 'api_keys', 'PORTALENG_API_TOKEN')
    #
    # try:
    #     with open(file_name, 'r') as file:
    #         return file.read()
    # except FileNotFoundError:
    #     print(f"File not found: {file_name}")
    # except Exception as e:
    #     print(f"An error occurred: {e}")


def applianceCliToShell(spsession):
    logging.info("Try to go to appliance shell from cli")
    api_key = get_api_key()

    logging.info(
        time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
        + ': Appliance cli PROMPT: '
        + str(spsession.after)
    )

    spsession.sendline("_spsshell")
    spsession.PROMPT = r"\[?admin@%s\s?\S+\]?\#? " % spsession.hostname
    spsession.prompt()

    pattern1 = re.compile(spsession.PROMPT)

    try:
        # First check if there is no access challenge and we have entered shell prompt
        if isinstance(spsession.after, (str, bytes)) and pattern1.match(spsession.after):
            logging.info(
                time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
                + ': Appliance shell PROMPT: '
                + str(spsession.after)
            )
            return
    except Exception as e:
        logging.debug(f"Regex check failed: {e}, after={spsession.after!r}")

    # Check if there is challenge response
    spsession.PROMPT = r"\(Challenge-Response\)"
    try:
        spsession.prompt()

        if "Challenge:" in (spsession.before.decode(errors="ignore")
                            if isinstance(spsession.before, bytes)
                            else str(spsession.before)):

            before_text = (
                spsession.before.decode(errors="ignore")
                if isinstance(spsession.before, bytes)
                else str(spsession.before)
            )

            match = re.search(r"Challenge:\s*(\S+)", before_text)
            if match:
                challenge = match.group(1)
                data = {"applianceChallenge": challenge}
                logging.info(f"Appliance in challenge response mode, challenge={challenge}")

                response = postPortalRestSession(PortalRestURL.SHELL_ACCESS % api_key, data, False)
                spsession.sendline(response.decode("utf-8"))
                spsession.sendline("\r\n")
            else:
                logging.error("Could not parse challenge from output:\n" + before_text)
                return
    except Exception as e:
        # If there is a failure in getting right challenge response, it goes back to config prompt
        spsession.PROMPT = r"%s \(config\) \# " % spsession.hostname
        spsession.prompt()
        logging.error(
            time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
            + f": Did not enter Appliance shell PROMPT: {spsession.after} ({e})"
        )
        exit(0)

    # If challenge response is accepted it goes to shell prompt
    spsession.PROMPT = r"\[?admin@%s\s?\S+\]?\#? " % spsession.hostname
    spsession.prompt()
    logging.info(
        time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
        + ': Appliance shell PROMPT: '
        + str(spsession.after)
    )



def applianceShellToCli(spsession):
    # logging.info("Try to go to appliance cli from shell")
    # prompt = spsession.interact.current_output.splitlines()[-1]
    # logging.info(time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + ': Appliance shell PROMPT: ' + str(prompt))
    # spsession.interact.send("cli")
    # spsession.interact.expect("%s >\s+" % spsession.hostname, timeout=90)
    # spsession.interact.send("en")
    # spsession.interact.expect("%s #\s+" % spsession.hostname, timeout=90)
    # spsession.interact.send("con t")
    # spsession.prompt = r"%s \(config\) \#\s+" % spsession.hostname
    # spsession.interact.expect(spsession.prompt, timeout=10)
    # spsession.interact.send('no cli session auto-logout')
    # spsession.interact.send('no cli session paging enable')
    # spsession.interact.expect(spsession.prompt,timeout=10)
    # prompt = spsession.interact.current_output.splitlines()[-1]
    # logging.info(time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + ': Appliance cli PROMPT: ' + str(prompt))
    logging.info("Try to go to appliance cli from shell")
    logging.info(time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + ': Appliance shell PROMPT: ' + str(spsession.after))
    spsession.sendline("cli")
    # spsession.prompt(10)
    spsession.expect("%s >" % spsession.hostname, timeout=90)
    spsession.sendline("en")
    # spsession.prompt(10)
    spsession.expect("%s #" % spsession.hostname, timeout=90)
    spsession.sendline("con t")
    spsession.PROMPT = r"%s \(config\) \# " % spsession.hostname
    spsession.prompt(10)
    spsession.sendline('no cli session auto-logout')
    spsession.prompt()
    spsession.sendline('no cli session paging enable')
    spsession.prompt()
    # spsession.sendline('logging local notice')
    # spsession.prompt()
    logging.info(time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + ': Appliance cli PROMPT: ' + str(spsession.after))

def generateDumpFile(spsession, dump_type, name=None):
    """
    Generate a dump file
    spsession: session connected to appliance
    dump_type: showtech/snapshot/sysdump/tcpdump
    name: the dump file name to generate
    """
    cmds = {"showtech": "showtech.sh > /var/opt/tms/showtech/%s",
            "snapshot": "pm process %s send-signal SIGQUIT",
            "sysdump":  "debug generate dump",
            "tcpdump":  "tcpdump -i bvi0 -w %s"}
    if dump_type == "showtech":
        applianceCliToShell(spsession)
        cmd = cmds[dump_type] % name
        logging.info("Execute: %s" % cmd)
        spsession.execute(cmd)
        applianceShellToCli(spsession)
    elif dump_type == "snapshot":
        cmd = cmds[dump_type] % name
        logging.info("Execute: %s" % cmd)
        spsession.execute(cmd)
        applianceCliToShell(spsession)
        for i in range(60):
            time.sleep(10)
            files = spsession.execute("ls /var/opt/tms/snapshots/")
            logging.info("Snapshots files: %s" % files)
            if name in files:
                break
        applianceShellToCli(spsession)
    elif dump_type == "sysdump":
        cmd = cmds[dump_type]
        logging.info("Execute: %s" % cmd)
        spsession.execute(cmd)
        time.sleep(180)
    elif dump_type == "tcpdump":
        cmd = cmds[dump_type] % name
        logging.info("Execute: %s" % cmd)
        spsession.sendline(cmd)
        time.sleep(5)
        spsession.sendline('\003')
        spsession.prompt()

def removeDumpFile(spsession, dump_type, name):
    """
    Remove a dump file
    spsession: session connected to appliance
    dump_type: showtech/snapshot/sysdump/tcpdump
    name: the dump file name to remove
    """
    cmds = {"showtech": "rm -f /var/opt/tms/showtech/%s",
            "snapshot": "rm -f /var/opt/tms/snapshots/%s",
            "sysdump":  "rm -f /var/opt/tms/sysdumps/%s",
            "tcpdump":  "rm -f /var/opt/tms/tcpdumps/%s",
            "log":      "rm -f /var/log/%s"}
    applianceCliToShell(spsession)
    cmd = cmds[dump_type] % name
    logging.info("Execute: %s" % cmd)
    spsession.execute(cmd)
    applianceShellToCli(spsession)

def showDumpFile(spsession, dump_type):
    """
    Show the dump files
    spsession: session connected to appliance
    dump_type: showtech/snapshot/sysdump/tcpdump
    """
    cmds = {"showtech": "ls /var/opt/tms/showtech/",
            "snapshot": "ls /var/opt/tms/snapshots/",
            "sysdump":  "ls /var/opt/tms/sysdumps/",
            "tcpdump":  "ls /var/opt/tms/tcpdumps/",
            "log": "ls /var/log/"}
    applianceCliToShell(spsession)
    cmd = cmds[dump_type]
    logging.info("Execute: %s" % cmd)
    ret = spsession.execute(cmd)
    applianceShellToCli(spsession)
    return ret.split()

def getActiveSesstions(spsession):
    """
    Get system information from appliance cli
    spsession: session connected to appliance
    return: a dict of system info
    """
    response = spsession.execute("show users")
    response = response.splitlines()[3:-1]
    active_sessions = []
    for entry in response:
        entry = entry.split(None,5)[:5]
        result = entry[:3]
        result.append('%s %s' % (entry[3],entry[4]))
            
        active_sessions.append(result)
    logging.info("System info: %s" % active_sessions)
    return active_sessions
    
def clearTraffic(spsession):
    spsession.execute("pm process statsd2 restart-action none")
    spsession.execute("pm process statsd2 terminate")
    applianceCliToShell(spsession)
    spsession.execute("rm -f /var/opt/tms/stats2/vertical/apps/*")
    spsession.execute("rm -f /var/opt/tms/stats2/vertical/dscp/*")
    spsession.execute("rm -f /var/opt/tms/stats2/vertical/tc/*")
    applianceShellToCli(spsession)
    spsession.execute("pm process statsd2 restart")
    
def resetAppPwd(spsession):
    spsession.execute("no enable password")
    spsession.execute("username admin password admin")
    spsession.execute("username monitor password monitor")
    spsession.execute("write memory")
    
def rebootApp(spsession, save_cfg = True, wait_time=200):
    if save_cfg == True:
        spsession.execute("write memory")
    spsession.execute("reboot")
    session.waitForAppliancesToReboot([spsession], final_wait=wait_time)
    logging.info("Wait for a few seconds...")
    time.sleep(45)

def enableNATPolicy(spsession, priority='10'):
    spsession.execute("nat-map map1 %s match protocol ip any any" % priority)
    spsession.execute("nat-map map1 %s set nat-type source-nat direction inbound nat-ip auto fallback disable" % priority)

def disableNATPolicy(spsession, priority=None):
    spsession.execute("system nat-all-inbound disable")
    spsession.execute("system nat-all-outbound disable")
    if priority: spsession.execute("no nat-map map1 %s" % priority)
    spsession.execute("write memory")

def enableDefNATPolicy(spsession):
    spsession.execute("system nat enable")
    spsession.execute("write memory")

def installLicense(spsession, vxoa_license):
    spsession.execute("license install {}".format(vxoa_license))
    spsession.execute("write memory")
    
def getQosmapActiveStat(spsession):
    result = {}
    raw_data = spsession.execute('show qos').splitlines()
    logging.info(raw_data)
    break_line = [x for x in raw_data if x.startswith('---')][0]
    index = raw_data.index(break_line)+1
    for map_line in raw_data[index:]:
        map_items = map_line.split()
        result[map_items[0]] = True if len(map_items) == 3 else False
    logging.info("Qosmap active stat: %s." % result)
    return result

def restoreQosmap(spsession):
    def_map = 'map1'
    maps = list(getQosmapActiveStat(spsession).keys())
    if def_map not in maps:
        createQosmap(spsession, def_map)
    else:
        maps.remove(def_map)
    spsession.execute('qos-map %s activate' % def_map)
    list(map(lambda x: spsession.execute('no qos-map ' + x), maps))
    spsession.execute("write memory")

def createQosmap(spsession, name):
    spsession.execute('qos-map %s 1 match protocol tcp any any' % name)
    spsession.execute("write memory")

def deleteRoutePolicies(spsession, map_name='map1'):
    response = spsession.execute("show route-map %s" % map_name)
    prios = re.findall(r'(\S*)\s*match', response)
    list(map(lambda x: printCliError(spsession.execute("no route-map %s %s" % (map_name, x))), prios))

def deleteOptPolicies(spsession, map_name='map1'):
    response = spsession.execute("show opt-map %s" % map_name)
    prios = re.findall(r'(\S*)\s*match', response)
    list(map(lambda x: printCliError(spsession.execute("no opt-map %s %s" % (map_name, x))), prios))

def deleteQoSPolicies(spsession, map_name='map1'):
    response = spsession.execute("show qos-map %s" % map_name)
    prios = re.findall(r'(\S*)\s*match', response)
    list(map(lambda x: printCliError(spsession.execute("no qos-map %s %s" % (map_name, x))), prios))

def deleteIpslaRules(spsession):
    config = spsession.execute("show running-config")
    cmds = re.findall(r'(ip-tracking.*?) attributes', config)
    list(map(lambda x: spsession.execute("no %s" % x), cmds))

def getPartitions(spsession):
    result = {}
    response = spsession.execute("show bootvar")
    par = re.findall(r'Partition (\d):', response)
    ver = re.findall(r'VXOA ([\d._]+)', response)
    result = dict(list(zip(par, ver)))
    result['last'] = re.findall(r'Last.*(\d)+', response)[0]
    result['next'] = re.findall(r'Next.*(\d)+', response)[0]
    logging.info("Current partitions: %s." % result)
    return result

def createPtTunnels(spsessions, tun_names=['ptt1', 'ptt2'], spa_ip='', spb_ip='', mode='no_encap'):
    sesa = spsessions[0]
    sesb = spsessions[1]
    name1 = tun_names[0]
    name2 = tun_names[1]
    if spa_ip == '':
        spa_ip = getSystemInfo(sesa)['Default Appliance IP']
    if spb_ip == '':
        spb_ip = getSystemInfo(sesb)['Default Appliance IP']
    sesa.execute('interface tunnel {} create {} {} 32 unshaped {}'.format(name1, spa_ip, spb_ip, mode))
    sesa.execute('interface tunnel {} admin up'.format(name1))
    sesb.execute('interface tunnel {} create {} {} 32 unshaped {}'.format(name2, spb_ip, spa_ip, mode))
    sesb.execute('interface tunnel {} admin up'.format(name2))

def verifyDelayJitterLossByTunbug(spsession, tunnel_id, flag=False, delay_jitter_loss="0 0 0"):
    logging.info("Verify delay,jitter or loss is introduced via tunbug command.")
    response = spsession.execute('tunbug -t -m 30 n o p %s' % tunnel_id, timeout=40)
    """
    Enter the tunnel id [0...257]: 265
    Tunnel[265]: PSB Counter: 70885 PMB Counter: 1  Time:0x57400f6bdc355
    index avg_psb_lat pmb_lat sla_lat avg_psb_loss pmb_loss sla_loss avg_psb_jit pmb_jit sla_jit
    ----- ----------- ------- ------- ------------ -------- -------- ----------- ------- -------
    1     0           0       0       6.890000     0.510000 5.620000 0           0       0      
    2     0           0       0       7.000000     0.510000 5.700000 0           0       0      
    3     3           0       2       6.970000     0.510000 5.670000 0           0       0      
    4     3           0       2       6.890000     0.510000 5.620000 0           0       0      
    5     3           0       2       6.920000     0.510000 5.640000 0           0       0      
    6     3           0       2       6.980000     0.510000 5.680000 0           0       0      
    7     0           0       0       7.150000     0.510000 5.820000 0           0       0      
    8     0           0       0       7.840000     0.510000 6.370000 0           0       0      
    9     0           0       0       8.520000     0.510000 6.920000 0           0       0      
    10    0           0       0       8.830000     0.510000 7.160000 0           0       0      
    11    3           0       2       9.260000     0.510000 7.510000 0           0       0  
    
    Done.
    """
    lines = response.splitlines()
    expected_delay = int(delay_jitter_loss.split()[0])
    expected_jitter = int(delay_jitter_loss.split()[1])
    expected_loss = int(delay_jitter_loss.split()[2])

    if bool(expected_delay) or flag:
        if not bool(expected_jitter):
            logging.info("Check avg_psb_lat")
            avg_lat = []
            for i in range(len(lines) - 2):
                if 4 < i < 33:
                    avg_lat.append(lines[i].split()[1])
            avg_lat = [float(i) for i in avg_lat]
            lat = sum(avg_lat) / len(avg_lat)
            logging.info("avg_psb_lat: %s" % lat)
            if flag:
                if lat - expected_delay > 3:
                    return False
            else:
                if lat / expected_delay < 0.6:
                    return False
        else:
            logging.info("Check latency with jitter")
            avg_lat_jit = []
            for i in range(len(lines) - 2):
                if 4 < i < 33:
                    avg_lat_jit.append(lines[i].split()[1])
            avg_lat_jit = [float(i) for i in avg_lat_jit]
            lat = sum(avg_lat_jit) / len(avg_lat_jit)
            logging.info("avg_psb_lat: %s" % lat)
            if lat < expected_delay or lat > (expected_delay + expected_jitter):
                return False

    if (bool(expected_jitter) and not bool(expected_delay)) or flag:
        logging.info("Check jitter without latency")
        avg_jit = []
        for i in range(len(lines) - 2):
            if 4 < i < 33:
                avg_jit.append(lines[i].split()[7])
        avg_jit = [float(i) for i in avg_jit]
        jit = sum(avg_jit) / len(avg_jit)
        logging.info("avg_psb_jit: %s" % jit)
        if flag:
            if jit - expected_jitter > 3:
                return False
        else:
            if jit / expected_jitter < 0.6:
                return False

    if bool(expected_loss) or flag:
        logging.info("Check avg_psb_loss")
        avg_loss = []
        for i in range(len(lines) - 2):
            if 4 < i < 33:
                avg_loss.append(lines[i].split()[4])
        avg_loss = [float(i) for i in avg_loss]
        loss = sum(avg_loss)/len(avg_loss)
        logging.info("avg_psb_loss: %s" % loss)
        if flag:
            if loss - expected_loss > 3:
                return False
        else:
            if loss/expected_loss < 0.6:
                return False
    return True

def verifyDelayJitterLossByTunbug819(spsession, tunnel_id, flag=False, delay_jitter_loss="0 0 0"):
    logging.info("Verify delay,jitter or loss is introduced via tunbug command.")
    response = spsession.execute('tunbug -t -m 30 n o p %s' % tunnel_id, timeout=40)
    """
    Enter the tunnel id [0...257]: 265
    Tunnel[265]:
   index avg_loss avg_lat avg_jit   
   ----- -------- ------- --------
   1     0.000000 69      1      
   2     0.000000 69      1      
   3     0.000000 69      1      
   4     0.000000 69      1      
   5     0.000000 69      1      
   6     0.000000 69      1      
   7     0.000000 69      1      
   8     0.000000 69      1      
   9     0.000000 69      1      
   10    0.000000 70      1      

   Done.
    """
    lines = response.splitlines()
    expected_delay = int(delay_jitter_loss.split()[0])
    expected_jitter = int(delay_jitter_loss.split()[1])
    expected_loss = int(delay_jitter_loss.split()[2])

    if bool(expected_delay) or flag:
        if not bool(expected_jitter):
            logging.info("Check avg_psb_lat")
            avg_lat = []
            for i in range(len(lines) - 2):
                if 4 < i < 33:
                    avg_lat.append(lines[i].split()[2])
            avg_lat = [float(i) for i in avg_lat]
            lat = sum(avg_lat) / len(avg_lat)
            logging.info("avg_psb_lat: %s" % lat)
            if flag:
                if lat - expected_delay > 3:
                    return False
            else:
                if lat / expected_delay < 0.6:
                    return False
        else:
            logging.info("Check latency with jitter")
            avg_lat_jit = []
            for i in range(len(lines) - 2):
                if 4 < i < 33:
                    avg_lat_jit.append(lines[i].split()[2])
            avg_lat_jit = [float(i) for i in avg_lat_jit]
            lat = sum(avg_lat_jit) / len(avg_lat_jit)
            logging.info("avg_psb_lat: %s" % lat)
            if lat < expected_delay or lat > (expected_delay + expected_jitter):
                return False

    if (bool(expected_jitter) and not bool(expected_delay)) or flag:
        logging.info("Check jitter without latency")
        avg_jit = []
        for i in range(len(lines) - 2):
            if 4 < i < 33:
                avg_jit.append(lines[i].split()[3])
        avg_jit = [float(i) for i in avg_jit]
        jit = sum(avg_jit) / len(avg_jit)
        logging.info("avg_psb_jit: %s" % jit)
        if flag:
            if jit - expected_jitter > 3:
                return False
        else:
            if jit / expected_jitter < 0.6:
                return False

    if bool(expected_loss) or flag:
        logging.info("Check avg_psb_loss")
        avg_loss = []
        for i in range(len(lines) - 2):
            if 4 < i < 33:
                avg_loss.append(lines[i].split()[1])
        avg_loss = [float(i) for i in avg_loss]
        loss = sum(avg_loss) / len(avg_loss)
        logging.info("avg_psb_loss: %s" % loss)
        if flag:
            if loss - expected_loss > 3:
                return False
        else:
            if loss / expected_loss < 0.6:
                return False
    return True
