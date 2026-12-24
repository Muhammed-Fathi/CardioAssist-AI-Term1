import 'package:flutter/material.dart';

import '../../../../core/di/app_dependencies.dart';
import '../../../../core/errors/api_exception.dart';
import '../../../../core/localization/account_strings.dart';
import '../../../auth/presentation/screens/login_screen.dart';
import 'fields_dialog.dart';
import 'text_list_screen.dart';

class AccountScreen extends StatefulWidget {
  const AccountScreen({super.key});

  @override
  State<AccountScreen> createState() => _AccountScreenState();
}

class _AccountScreenState extends State<AccountScreen> {
  AccountStrings get l10n => AccountStrings.of(context);

  void _message(String text) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(text)));
  }

  Future<void> _run(Future<void> Function() action) async {
    try {
      await action();
    } catch (e) {
      if (!mounted) return;
      _message(e is ApiException && e.code == 'invalid_credentials'
          ? l10n.wrongPassword
          : l10n.errorText(e));
    }
  }

  Future<bool> _sure(String title) async =>
      await showDialog<bool>(
        context: context,
        builder: (dialog) => AlertDialog(
          title: Text(title),
          content: Text(l10n.sure),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(dialog, false),
              child: Text(l10n.cancel),
            ),
            TextButton(
              onPressed: () => Navigator.pop(dialog, true),
              child: Text(l10n.ok),
            ),
          ],
        ),
      ) ??
      false;

  Future<void> _password() async {
    final v = await showDialog<List<String>>(
      context: context,
      builder: (_) => FieldsDialog(
        title: l10n.changePassword,
        action: l10n.ok,
        labels: [l10n.currentPassword, l10n.newPassword],
        obscure: true,
      ),
    );
    if (v == null) return;
    await _run(() async {
      await AppDependencies.account.changePassword(v[0], v[1]);
      _message(l10n.done);
    });
  }

  Future<void> _link() async {
    final v = await showDialog<List<String>>(
      context: context,
      builder: (_) => FieldsDialog(
        title: l10n.link,
        action: l10n.agreeLink,
        labels: [l10n.code, l10n.identifier],
      ),
    );
    if (v == null) return;
    await _run(() async {
      await AppDependencies.account.linkDoctor(v[0], v[1]);
      _message(l10n.done);
    });
  }

  Future<void> _unlink() => _run(() async {
        final active = (await AppDependencies.assignments.getAssignments())
            .where((a) => a.active)
            .toList();
        if (!mounted) return;
        if (active.isEmpty) {
          _message(l10n.noDoctor);
          return;
        }
        final label = active.first.doctorLabel ?? '';
        if (!await _sure('${l10n.unlink} $label')) return;
        await AppDependencies.account.revokeDoctor(active.first.id);
        _message(l10n.done);
      });

  Future<void> _consent() => _run(() async {
        if (!await _sure(l10n.consent)) return;
        await AppDependencies.account.revokeConsent();
        try {
          await AppDependencies.auth.logout();
        } catch (_) {}
        if (!mounted) return;
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (_) => const LoginScreen()),
          (route) => false,
        );
      });

  Future<void> _sessions() => _run(() async {
        final sessions = await AppDependencies.account.sessions();
        if (!mounted) return;
        await showModalBottomSheet<void>(
          context: context,
          builder: (sheet) => ListView(
            children: [
              for (final s in sessions)
                ListTile(
                  title: Text(s.createdAt),
                  subtitle: s.current ? Text(l10n.thisDevice) : null,
                  trailing: s.current
                      ? null
                      : IconButton(
                          icon: const Icon(Icons.delete_outline),
                          onPressed: () {
                            Navigator.pop(sheet);
                            _run(() async {
                              await AppDependencies.account
                                  .revokeSession(s.id);
                              _message(l10n.done);
                            });
                          },
                        ),
                ),
            ],
          ),
        );
      });

  void _timeline() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => TextListScreen(
          title: l10n.timeline,
          load: () async => [
            for (final e in await AppDependencies.account.timeline())
              '${e.kind}\n${e.status}\n${e.createdAt}',
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    Widget tile(IconData icon, String title, VoidCallback onTap) =>
        ListTile(leading: Icon(icon), title: Text(title), onTap: onTap);

    return Scaffold(
      appBar: AppBar(title: Text(l10n.title)),
      body: ListView(
        children: [
          tile(Icons.lock_outline, l10n.changePassword, _password),
          tile(Icons.devices, l10n.sessions, _sessions),
          tile(Icons.person_add_alt, l10n.link, _link),
          tile(Icons.person_remove_outlined, l10n.unlink, _unlink),
          tile(Icons.history, l10n.timeline, _timeline),
          tile(Icons.privacy_tip_outlined, l10n.consent, _consent),
        ],
      ),
    );
  }
}