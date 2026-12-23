

import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/localization/onboarding_strings.dart';
import '../models/onboarding_model.dart';

class OnboardingPage extends StatelessWidget {
  final OnboardingModel model;
  final AppStrings strings;

  const OnboardingPage({
    super.key,
    required this.model,
    required this.strings,
  });

  @override
  Widget build(BuildContext context) {
    final isDark =
        Theme.of(context).brightness == Brightness.dark;

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),

      child: Column(
        children: [
          const SizedBox(height: 20),

          // Illustration Container
          Expanded(
            flex: 6,

            child: Container(
              width: double.infinity,

              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: isDark
                      ? [
                          AppColors.darkSurface,
                          const Color(0xFF35232B),
                        ]
                      : [
                          AppColors.lightSurface,
                          AppColors.lightSoftAccent,
                        ],

                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),

                borderRadius: BorderRadius.circular(32),
              ),

              child: Center(
                child: _buildIllustration(context),
              ),
            ),
          ),

          const SizedBox(height: 36),

          // Title and Description
          Expanded(
            flex: 3,

            child: Column(
              children: [
                Text(
                  model.title,

                  textAlign: TextAlign.center,

                  style: Theme.of(context)
                      .textTheme
                      .headlineLarge
                      ?.copyWith(
                        fontSize: 27,
                        height: 1.35,
                        fontWeight: FontWeight.bold,
                      ),
                ),

                const SizedBox(height: 16),

                Text(
                  model.description,

                  textAlign: TextAlign.center,

                  style: Theme.of(context)
                      .textTheme
                      .bodyMedium
                      ?.copyWith(
                        fontSize: 15,
                        height: 1.7,
                        color: isDark
                            ? AppColors.darkMutedText
                            : AppColors.lightMutedText,
                      ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ================= ILLUSTRATIONS =================

  Widget _buildIllustration(BuildContext context) {
    final isDark =
        Theme.of(context).brightness == Brightness.dark;

    final primaryColor =
        Theme.of(context).colorScheme.primary;

    switch (model.illustrationIndex) {

      // First Page: Heart Animation
      case 0:
        return Lottie.asset(
          'lib/animations/animation_heart.json',

          width: 260,
          height: 260,

          fit: BoxFit.contain,
          repeat: true,

          errorBuilder: (context, error, stackTrace) {
            return Icon(
              Icons.favorite_rounded,
              size: 130,
              color: primaryColor,
            );
          },
        );

      // Second Page: Heart Monitoring
      case 1:
        return _IllustrationIcon(
          icon: Icons.monitor_heart_rounded,
          color: primaryColor,
          secondaryIcon: Icons.watch_rounded,
          isDark: isDark,
        );

      // Third Page: AI and Heart Health
      case 2:
        return _IllustrationIcon(
          icon: Icons.psychology_rounded,
          color: primaryColor,
          secondaryIcon: Icons.favorite_rounded,
          isDark: isDark,
        );

      default:
        return Icon(
          Icons.favorite_rounded,
          size: 120,
          color: primaryColor,
        );
    }
  }
}

// ================= ILLUSTRATION WIDGET =================

class _IllustrationIcon extends StatelessWidget {
  final IconData icon;
  final IconData secondaryIcon;
  final Color color;
  final bool isDark;

  const _IllustrationIcon({
    required this.icon,
    required this.color,
    required this.secondaryIcon,
    required this.isDark,
  });

  @override
  Widget build(BuildContext context) {
    final backgroundColor = isDark
        ? AppColors.darkSoftAccent
        : AppColors.lightSoftAccent;

    return Stack(
      alignment: Alignment.center,

      children: [
        // Outer Circle
        Container(
          width: 190,
          height: 190,

          decoration: BoxDecoration(
            color: color.withValues(alpha: 0.10),
            shape: BoxShape.circle,
          ),
        ),

        // Main Circle
        Container(
          width: 135,
          height: 135,

          decoration: BoxDecoration(
            color: backgroundColor.withValues(alpha: 0.65),
            shape: BoxShape.circle,
          ),

          child: Icon(
            icon,
            size: 90,
            color: color,
          ),
        ),

        // Small Secondary Icon
        Positioned(
          right: 5,
          bottom: 25,

          child: Container(
            padding: const EdgeInsets.all(14),

            decoration: BoxDecoration(
              color: color,
              shape: BoxShape.circle,
              boxShadow: [
                BoxShadow(
                  color: color.withValues(alpha: 0.25),
                  blurRadius: 12,
                  spreadRadius: 2,
                ),
              ],
            ),

            child: Icon(
              secondaryIcon,
              color: Colors.white,
              size: 32,
            ),
          ),
        ),
      ],
    );
  }
}
