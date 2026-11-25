import eslint from "@eslint/js";
import eslintComments from "@eslint-community/eslint-plugin-eslint-comments";
import { defineConfig } from "eslint/config";
import eslintConfigPrettier from "eslint-config-prettier";
import { createTypeScriptImportResolver } from "eslint-import-resolver-typescript";
import eslintPluginAstro from "eslint-plugin-astro";
import importPlugin, { createNodeResolver } from "eslint-plugin-import-x";
import globals from "globals";
import tseslint from "typescript-eslint";

function typechecked(configs) {
  return configs.map((config) => ({
    ...config,
    files: ["**/*.ts"],
    languageOptions: {
      ...config.languageOptions,
      parserOptions: {
        ...config.languageOptions?.parserOptions,
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
  }));
}

const clockAndRandomSelectors = [
  {
    selector: "CallExpression[callee.name='Date'][arguments.length=0]",
    message:
      "Date() with no argument reads the clock. Pass an explicit instant.",
  },
  {
    selector: "NewExpression[callee.name='Date'][arguments.length=0]",
    message:
      "new Date() with no argument reads the clock. Pass an explicit instant.",
  },
  {
    selector:
      "CallExpression[callee.object.name='Date'][callee.property.name='now']",
    message: "Date.now() reads the clock. Pass an explicit instant.",
  },
  {
    selector:
      "CallExpression[callee.object.name='Math'][callee.property.name='random']",
    message: "Math.random() is not deterministic.",
  },
  {
    selector:
      "CallExpression[callee.object.name='performance'][callee.property.name='now']",
    message: "performance.now() reads a clock.",
  },
  {
    selector:
      "CallExpression[callee.object.name='crypto'][callee.property.name='randomUUID']",
    message: "crypto.randomUUID() is not deterministic.",
  },
  {
    selector:
      "CallExpression[callee.object.name='crypto'][callee.property.name='getRandomValues']",
    message: "crypto.getRandomValues() is not deterministic.",
  },
  {
    selector: "CallExpression[callee.property.name='localeCompare']",
    message:
      "localeCompare order differs across machines. Use stableSortByKey.",
  },
];

export default defineConfig(
  {
    ignores: [
      "dist/**",
      "node_modules/**",
      ".astro/**",
      "coverage/**",
      "pnpm-lock.yaml",
    ],
  },
  eslint.configs.recommended,
  ...eslintPluginAstro.configs.recommended,
  ...eslintPluginAstro.configs["jsx-a11y-strict"],
  ...typechecked(tseslint.configs.strictTypeChecked),
  ...typechecked(tseslint.configs.stylisticTypeChecked),
  {
    files: ["public/sw.js"],
    languageOptions: {
      globals: globals.serviceworker,
    },
  },
  {
    files: ["**/*.{js,mjs}"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "module",
      globals: globals.node,
    },
  },
  eslintConfigPrettier,
  {
    plugins: {
      import: importPlugin,
      "eslint-comments": eslintComments,
    },
    linterOptions: {
      reportUnusedDisableDirectives: "error",
    },
    settings: {
      "import-x/core-modules": [
        "astro:content",
        "astro:i18n",
        "astro:transitions",
      ],
      "import-x/extensions": [".js", ".mjs", ".cjs", ".ts", ".astro"],
      "import-x/parsers": {
        "@typescript-eslint/parser": [".ts"],
        "astro-eslint-parser": [".astro"],
        espree: [".js", ".mjs", ".cjs"],
      },
      "import-x/resolver-next": [
        createTypeScriptImportResolver({
          alwaysTryTypes: true,
          project: "./tsconfig.json",
        }),
        createNodeResolver(),
      ],
    },
    rules: {
      "eslint-comments/no-unlimited-disable": "error",
      "eslint-comments/no-unused-disable": "error",
      "eslint-comments/require-description": "error",
      "import/no-cycle": "error",
      "import/no-duplicates": ["error", { "prefer-inline": true }],
      "import/order": [
        "error",
        {
          alphabetize: { caseInsensitive: true, order: "asc" },
          groups: [
            "builtin",
            "external",
            "internal",
            "parent",
            "sibling",
            "index",
            "type",
          ],
          "newlines-between": "always",
        },
      ],
      "no-console": "error",
      "no-restricted-syntax": ["error", ...clockAndRandomSelectors],
    },
  },
);
