import unittest_globals
import time
import spassert
import session
import logging

def createWanemCliSession(index=0, user=None, password=None, ssh_private_key=None):
    ''' 
    Create persistent cli session to wanem for the entire duration of the tests
    '''
    #we_info = sorted(unittest_globals.UnitTestGlobals.getTestbed().WEs())[index]
    we_info = unittest_globals.UnitTestGlobals.getTestbed().WEs()[index]
    attempt = 0
    while True:
        try:
            loggedin = False
            ret = session.Wan_Emulator(we_info, user=user, password=password, ssh_private_key=ssh_private_key)
            loggedin = True
            break
        except:
            # retry after 5 seconds
            time.sleep(5)
        finally:
            attempt = attempt + 1
            if attempt > 10 and loggedin == False:
                spassert(False, "Unable to log in to the wanem.")
    return ret

def closeWanemCliSession(wanemsession):
    if wanemsession is not None:
        wanemsession.close()

def cfgWanDelayLoss(wanemsession, eth1_cfg, eth2_cfg):
    """
    wanemsession: cli session to wanem
    eth1_cfg, eth2_cfg: "'In Rate' 'Out Rate' 'Delay' 'Loss'", e.g. "20000 20000 0 0"
    """
    version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
    # part1
    # old: labtools:/export/home/sqa/tools
    # new: sponges1:/sqa/tools
    cmds1 = ['mkdir /tools',
             'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version, 'cd /tools/lib']
    for cmd in cmds1:
        logging.info('Execute cmd: %s' % cmd)
        ret = wanemsession.execute(cmd)
        logging.info('Response: %s' % ret)

    # part2
    logging.info('Execute cmd: %s' % 'ls')
    ret = wanemsession.execute('ls')
    logging.info('Response: %s' % ret)
    if 'kwanem.FC%s.ko' % version in ret:
        cmd_insmod = 'insmod kwanem.FC%s.ko' % version
        #cmd_remove = 'rm -rf /tools config kwanem.FC%s.ko' % version
        cmd_remove = 'rm -rf config kwanem.FC%s.ko' % version
    else:
        cmd_insmod = 'insmod kwanem.ko'
        #cmd_remove = 'rm -rf /tools config kwanem.ko'
        cmd_remove = 'rm -rf config kwanem.ko'

    # part3
    cmds2 = [cmd_insmod,
             'cd /root',
             'echo -ne "eth1 %s\neth2 %s\n" > config' % (eth1_cfg, eth2_cfg), 'cat config > /proc/kwanem/config',
             'umount /tools', cmd_remove, 'cat /proc/kwanem/config_adapters']
    for cmd in cmds2:
        logging.info('Execute cmd: %s' % cmd)
        ret = wanemsession.execute(cmd)
        logging.info('Response: %s' % ret)

def cfgWanCloudDelayJitterLoss(wanemsession, eth1_cfg, eth2_cfg):
    """
    wanemsession: cli session to wanem
    eth1_cfg, eth2_cfg: "'delay' 'jitter' 'loss' ", e.g. "20 20 0.5"
    format: cloud frominterface tointerface [delay [jitter [loss]]]
    e.g. cloud eth0 eth1 30 0 0.8
         cloud eth1 eth0 40 10 2.0
    """
    version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
    # old: labtools:/export/home/sqa/tools
    # new: sponges1:/sqa/tools
    # part1
    cmds1 = ['mkdir /tools', 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
            'cd /tools/lib']
    for cmd in cmds1:
        logging.info('Execute cmd: %s' % cmd)
        ret = wanemsession.execute(cmd)
        logging.info('Response: %s' % ret)

    # part2
    logging.info('Execute cmd: %s' % 'ls')
    ret = wanemsession.execute('ls')
    logging.info('Response: %s' % ret)
    if 'kwanem.FC%s.ko' % version in ret:
        cmd_insmod = 'insmod kwanem.FC%s.ko' % version
        cmd_remove = 'rm -rf config kwanem.FC%s.ko' % version
    else:
        cmd_insmod = 'insmod kwanem.ko'
        cmd_remove = 'rm -rf config kwanem.ko'

    # part3
    cmds2 = [cmd_insmod,
            'cd /root',
            'echo -ne "cloud eth1 eth2 %s\ncloud eth2 eth1 %s\n" > config' % (eth1_cfg, eth2_cfg),
            'cat config > /proc/kwanem/config',
            'umount /tools', cmd_remove, 'cat /proc/kwanem/config_matrix']
    for cmd in cmds2:
        logging.info('Execute cmd: %s' % cmd)
        ret = wanemsession.execute(cmd)
        logging.info('Response: %s' % ret)

def rmWanemDelay(wanemsession, interface="eth1"):
    version = int(wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'"))
    if version >= 36:
        wanemsession.execute("tc qdisc del dev %s root" % interface)
    else:
        wanemsession.execute('rmmod kwanem')
