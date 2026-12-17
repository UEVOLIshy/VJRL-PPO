import argparse
from tokenize import group


def _str2bool(value):
    """Parse a boolean command-line value ('True'/'False'/'1'/'0')."""
    if isinstance(value, bool):
        return value

    text = str(value).strip().lower()

    if text in ("true", "1", "yes", "y"):
        return True

    if text in ("false", "0", "no", "n"):
        return False

    raise argparse.ArgumentTypeError(
        f"Expected a boolean value, got {value!r}."
    )


def get_config():
    """Argument parser for the released VJRL-PPO implementation.

    Only the argument groups needed by the proposed method are kept
    (the original framework config also defined SAC/DQN/self-play groups,
    which are irrelevant here and were removed).
    """
    parser = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter)
    parser = _get_prepare_config(parser)
    parser = _get_replaybuffer_config(parser)
    parser = _get_network_config(parser)
    parser = _get_recurrent_config(parser)
    parser = _get_optimizer_config(parser)
    parser = _get_ppo_config(parser)
    parser = _get_vjrl_config(parser)
    parser = _get_hyperparameter_search_config(parser)
    return parser


def _get_prepare_config(parser: argparse.ArgumentParser):
    """
    Prepare parameters:
        --env-name <str>
            specify the name of environment
        --algorithm-name <str>
            specifiy the algorithm, including `["ppo", "mappo"]`
        --experiment-name <str>
            an identifier to distinguish different experiment.
        --seed <int>
            set seed for numpy and torch
        --cuda
            by default False, will use CPU to train; or else will use GPU;
        --n-training-threads <int>
            number of training threads working in parallel. by default 1
        --n-rollout-threads <int>
            number of parallel envs for training rollout. by default 4
        --n-render-rollout-threads <int>
            number of parallel envs for rendering, could only be set as 1 for some environments.
        --num-env-steps <float>
            number of env steps to train (default: 1e7)
        --_model-dir <str>
            by default None. set the path to pretrained _model.
        --use-tensorboard
            [for tensorboard usage], by default False, if set, will log date to tensorboard server.
        --user-name <str>
            [for wandb usage], to specify user's name for simply collecting training data.
        --wandb-name <str>
            [for wandb usage], to specify user's name for simply collecting training data.
    """
    group = parser.add_argument_group("Prepare parameters")
    group.add_argument("--env-name", type=str, default='SingleCombat',
                       choices=["MultipleCombat", "SingleControl", "SingleCombat"],
                       help="specify the name of environment")
    group.add_argument("--algorithm-name", type=str, default='vjrl_ppo',
                       choices=["vjrl_ppo", "vjrl_npg"],
                       help="Algorithm to run: vjrl_ppo (proposed) or vjrl_npg (NPG policy optimizer variant)")
    group.add_argument("--experiment-name", type=str, default="1v1ShootMissile",
                       choices=["1v1ShootMissile", "train_controller", "2v2ShootMissile"],
                       help="An identifier to distinguish different experiment.")
    # scenario name used by the (external) training harness; the simulator itself is not included
    group.add_argument('--scenario-name', type=str, default='1v1/ShootMissile/1VsBaseline',
                       choices=["1/roll", "1/straight", "1/overload", "1v1/ShootMissile/1VsBaseline",
                                "nvn/ShootMissile/2Vs2Baselines"],
                       help="Which scenario to run on, need to consist with env name")
    group.add_argument("--seed", type=int, default=3,
                       help="Random seed for numpy/torch")
    group.add_argument("--cuda", action='store_true', default=True,
                       help="By default False, will use CPU to train; or else will use GPU;")
    group.add_argument("--n-training-threads", type=int, default=1,
                       help="Number of torch threads for training (default 1)")
    group.add_argument("--n-rollout-threads", type=int, default=8,
                       help="Number of parallel envs for training/evaluating rollout (default 4)")
    group.add_argument("--n-render-rollout-threads", type=int, default=1,
                       help="Number of parallel envs for training/evaluating rollout (default 1)")
    group.add_argument("--num-env-steps", type=float, default=1e8,
                       help='Number of environment steps to train (default: 3e7)')
    group.add_argument("--hyperparameter-search", type=bool, default=False,
                       help='switch of search hyperparameter (default: False)')
    group.add_argument("--hyperparameter-search-method", type=str, default="orthogonal",
                       help='method of search hyperparameter (default: None, uniform, orthogonal, latin_hypercube)')
    group.add_argument("--use-tensorboard", action='store_true', default=True,
                       help="[for tensorboard usage], by default False.")
    group.add_argument("--user-name", type=str, default='shihy',
                       help="for setprobtitle use")
    group.add_argument("--tensorboard-name", type=str, default='shihy',
                       help="[for tensorboard usage], to specify user's name for simply collecting training data.")
    return parser


def _get_replaybuffer_config(parser: argparse.ArgumentParser):
    """
    Replay Buffer parameters:
        --gamma <float>
            discount factor for rewards (default: 1.0, episodic undiscounted return)
        --buffer-size <int>
            the maximum storage in the buffer.
        --use-proper-time-limits
            by default, the return value does consider limits of time. If set, compute returns with considering time limits factor.
        --use-gae
            by default, use generalized advantage estimation. If set, do not use gae.
        --gae-lambda <float>
            gae lambda parameter (default: 0.95)
    """
    group = parser.add_argument_group("Replay Buffer parameters")
    group.add_argument("--buffer-sample-type", type=str, default='episode_batch',
                       choices=["flatten_batch", "agent_batch", "episode_batch"],
                       help='sample type while sampling from buffer')
    group.add_argument("--only-sample-terminal-episodes", type=bool, default=True,
                       help='if only sample episodes had terminal, if "False" then sample all episodes' )
    group.add_argument("--use-prior-sample", type=bool, default=False,
                       help='if use prior sample, if "True" then sample episodes from win and defeat buffer equal prob')
    group.add_argument("--buffer-clear-after-train", type=bool, default=False,
                       help='if clear replaybuffer after train')
    group.add_argument("--gamma", type=float, default=1.0,
                       help='discount factor for rewards (default: 1.0, episodic undiscounted return)')
    group.add_argument("--buffer-size", type=int, default=24,
                       help="maximum storage in the buffer. Take about 2 times the episode length.")
    group.add_argument("--mini-batch-size", type=int, default=3,
                       help='mini batch size (default: 1024)')
    group.add_argument("--once-train-sample-size", type=int, default=3500,
                       help='max length of single episode (default: 1024)')
    group.add_argument("--episode-length", type=int, default=3500,
                       help='max length of single episode (default: 1024)')
    group.add_argument("--use-proper-time-limits", action='store_true', default=False,
                       help='compute returns taking into account time limits')
    group.add_argument("--use-gae", action='store_false', default=False,
                       help='Whether to use generalized advantage estimation')
    group.add_argument("--gae-lambda", type=float, default=0.8,
                       help='gae lambda parameter (default: 0.95)')
    group.add_argument("--use-reward-reshaping", action='store_false', default=False,
                       help='Whether to use reward scaling')
    group.add_argument("--reward-reshaping-type", type=int, default=2,
                       help='choose reward reshaping type:1 normalization; 2 scaling; 3 reshaping tpye 1; (default: 1.0)')
    group.add_argument("--use-hit-reward-reshape", action='store_false', default=False,
                       help='if use hit reward reshape')
    group.add_argument("--hit-reward-reshape-ratio", type=float, default=1.0,
                       help='if use hit reward reshape, the hit reward reshape percentage')
    return parser


def _get_network_config(parser: argparse.ArgumentParser):
    """
    Network parameters:
        --hidden-size <str>
            dimension of hidden layers for mlp pre-process networks
        --act-hidden-size <int>
            dimension of hidden layers for actlayer
        --activation-id <int>
            choose 0 to use Tanh, 1 to use ReLU, 2 to use LeakyReLU, 3 to use ELU
        --use-feature-normalization <bool>
            by default False, otherwise apply LayerNorm to normalize feature extraction inputs.
        --gain <float>
            by default 0.01, use the gain # of last action layer
        --use-orthogonal-init <bool>
            Whether to use orthogonal init network parameters
    """
    group = parser.add_argument_group("Network parameters")
    group.add_argument("--hidden-size", type=str, default='128 256 256 128',
                       help="Dimension of hidden layers for mlp pre-process networks (default '128 128')")
    group.add_argument("--act-hidden-size", type=str, default='128 128',
                       help="Dimension of hidden layers for actlayer (default '128 128')")
    group.add_argument("--activation-id", type=int, default=1,
                       help="Choose 0 to use Tanh, 1 to use ReLU, 2 to use LeakyReLU, 3 to use ELU (default 1)")
    group.add_argument("--use-dropout", action='store_true', default=False,
                       help="if add dropout layer in all actor and critic nn layer")
    group.add_argument("--dropout-ratio", type=float, default=0.35,
                       help="dropout ratio,the more difficult the task, the smaller the value(0.2-0.5)")
    group.add_argument("--use-feature-normalization", action='store_true', default=False,
                       help="Whether to apply LayerNorm to the feature extraction inputs")
    group.add_argument("--gain", type=float, default=0.01,
                       help="The gain # of last action layer")
    group.add_argument("--use-prior", action='store_true', default=False,
                       help="Whether to use prior human prior knowledge info to update network, use only on missile shoot task")
    group.add_argument("--use-orthogonal-init", action='store_true', default=False,
                       help="Whether to use orthogonal init network parameters  (default: True)")
    group.add_argument("--dist-name", type=str, default='Normal',
                       help="action sampling distribution:Normal, Beta (default: Normal)")
    group.add_argument("--finite-motion-exploration-suppression", type=bool, default=False,
                       help="Suppress the exploration probability for actions with a finite number of uses during exploration")
    group.add_argument("--finite-motion-exploration-probability", type=float, default=1/200,
                       help="Expected exploration probability of finite number of actions")
    return parser


def _get_recurrent_config(parser: argparse.ArgumentParser):
    """
    Recurrent parameters:
        --use-recurrent-policy <bool>
            by default, use Recurrent Policy. If set, do not use.
        --recurrent-hidden-size <int>
            Dimension of hidden layers for recurrent layers (default 128).
        --recurrent-hidden-layers <int>
            The number of recurrent layers (default 1).
        --data-chunk-length <int>
            Time length of chunks used to train a recurrent_policy, default 10.
    """
    group = parser.add_argument_group("Recurrent parameters")
    group.add_argument("--use-recurrent-policy", action='store_false', default=False,
                       help='Whether to use a recurrent policy')
    group.add_argument("--rnn-type", type=str, default='GRU',
                       choices=["multi_attention", "transformer", "GRU"],
                       help='type of rnn layer')
    group.add_argument("--rnn-dropout-ratio", type=float, default=0.35,
                       help="ratio of dropout in rnn if used")
    group.add_argument("--recurrent-hidden-size", type=int, default=128,
                       help="Dimension of hidden layers for recurrent layers (default 128)")
    group.add_argument("--recurrent-hidden-layers", type=int, default=1,
                       help="The number of recurrent layers (default 1)")
    group.add_argument("--data-chunk-length", type=int, default=300,
                       help="Time length of chunks used to train a recurrent_policy (default 10)")
    return parser


def _get_optimizer_config(parser: argparse.ArgumentParser):
    """
    Optimizer parameters:
        --lr <float>
            learning rate parameter (default: 5e-4, fixed).
        --use-lr-decay <bool>
            whether use learning rate decay
        --lr_a <float>
            learning rate of actor (default: 5e-4)
        --lr_c <float>
            learning rate of critic (default: 5e-4)
        --optimizer-name <str>
            set optimizer name (default: Adam)
        --set_optimizer_parser1 <float>
            set first optimizer parser
        --set_optimizer_parser2 <float>
            set second optimizer parser
    """
    group = parser.add_argument_group("Optimizer parameters")
    group.add_argument("--lr", type=float, default=5e-4, help='learning rate (default: 5e-4)')
    group.add_argument("--use-lr-decay", action='store_false', default=False,
                       help='learning rate decay (default: false)')
    group.add_argument("--lr-decay-type", type=str, default='rely_reward',
                       choices=['rely_step', 'rely_reward', 'rely_success'],
                       help='chose lr decay type')
    group.add_argument("--maximum-reward-value", type=float, default=80, help="The theoretical maximum reward value")
    group.add_argument("--lr-a", type=float, default=5e-4, help='learning rate of actor (default: 5e-4)')
    group.add_argument("--lr-c", type=float, default=1e-4, help='learning rate of critic (default: 5e-4)')
    group.add_argument("--optimizer-name", type=str, default='Adam', help='set optimizer name (default: Adam)')
    group.add_argument("--set-optimizer-parser1", type=float, default=1e-5,
                       help="set first optimizer parser, such as adam epsilon=1e-5")
    group.add_argument("--set-optimizer-parser2", type=float, default=0, help="set second optimizer parser")
    group.add_argument("--l2-regular-ratio", type=float, default=0.000,
                       help="L2 Regularization coefficient, Enable L2 regular if greater than 0 else Unable")
    return parser


def _get_ppo_config(parser: argparse.ArgumentParser):
    """
    PPO parameters:
        --ppo-epoch <int>
            number of ppo epochs (default: 10)
        --clip-param <float>
            ppo clip parameter (default: 0.2)
        --use-clipped-value-loss
            by default false. If set, clip value loss.
        --num-mini-batch <int>
            number of batches for ppo (default: 1)
        --value-loss-coef <float>
            ppo value loss coefficient (default: 1)
        --entropy-coef <float>
            ppo entropy term coefficient (default: 0.01)
        --use-max-grad-norm
            by default, use max norm of gradients. If set, do not use.
        --max-grad-norm <float>
            max norm of gradients (default: 0.5)
    """
    group = parser.add_argument_group("PPO parameters")
    group.add_argument("--ppo-epoch", type=int, default=7,
                       help='number of ppo epochs (default: 10)')
    group.add_argument("--clip-param", type=float, default=0.025,
                       help='ppo clip parameter (default: 0.2)')
    group.add_argument("--use-clipped-value-loss", action='store_true', default=False,
                       help="By default false. If set, clip value loss.")
    group.add_argument("--num-mini-batch", type=int, default=5,
                       help='number of batches for ppo (default: 1)')
    group.add_argument("--value-loss-coef", type=float, default=16,
                       help='ppo value loss coefficient (default: 1)')
    group.add_argument("--entropy-coef", type=float, default=0.01,
                       help='entropy term coefficient (default: 0.01)')
    group.add_argument("--use-max-grad-norm", action='store_true', default=True,
                       help="By default, use max norm of gradients. If set, do not use.")
    group.add_argument("--max-grad-norm", type=float, default=2,
                       help='max norm of gradients (default: 2)')
    group.add_argument("--use-ppo-explore-decay", action='store_false', default=False,
                       help='learning rate decay (default: false)')
    group.add_argument("--ppo-explore-decay-type", type=str, default='rely_reward',
                       choices=['rely_step', 'rely_reward', 'rely_success'],
                       help='chose lr decay type')
    return parser


def _get_vjrl_config(parser: argparse.ArgumentParser):
    """
    VJRL gate parameters:
        --q-beta <float>
            Weight of the ensemble-disagreement term in the gate score
            s_t = dQ_t + beta * sigma_t (default: 1.0).
            Set to 0.0 for the point-estimate gate ablation.
        --q-audit-prob <float>
            Probability of turning a gate hold into a forced PPO query
            during training (default: 0.02). 0.0 disables the audit
            (the "No-Audit" ablation).
        --q-use-composite-policy-target <bool>
            Whether the Q TD target uses the composite query/hold gate
            (default: True). False is the "PPO-only target" ablation.
        --q-chunk-tail-return <bool>
            Whether the bootstrap of the last transition of each Q chunk is
            completed with the discounted return-to-go of the stored episode
            tail (default: True). False restores pure TD.
        --q-tail-mix-alpha <float>
            Blend coefficient at the chunk boundary:
                y = r + gamma * [(1 - alpha) * Qbar + alpha * G]
            alpha = 1.0 (default) uses the full MC tail; 0.0 is pure TD;
            0 < alpha < 1 interpolates. Ignored when
            --q-chunk-tail-return is False.
    """
    group = parser.add_argument_group("VJRL gate parameters")
    group.add_argument("--q-beta", type=float, default=1.0,
                       help='weight of the ensemble disagreement in the gate score (default: 1.0)')
    group.add_argument("--q-audit-prob", type=float, default=0.02,
                       help='probability of turning a gate hold into a PPO query (default: 0.02; 0 disables)')
    group.add_argument("--q-use-composite-policy-target", type=_str2bool, default=True,
                       metavar='BOOL',
                       help='use the composite query/hold gate in the Q TD target '
                            '(default: True; False = PPO-only target ablation)')
    group.add_argument("--q-chunk-tail-return", type=_str2bool,
                       dest="use_chunk_tail_return", default=True,
                       metavar='BOOL',
                       help='complete the chunk-tail bootstrap with the stored '
                            'episode return-to-go (default: True; False = pure TD)')
    group.add_argument("--q-tail-mix-alpha", type=float, default=1.0,
                       help='chunk-boundary blend: 1.0 = full MC tail, '
                            '0.0 = pure TD (default: 1.0)')

    # NPG actor-update parameters (used only when --algorithm-name vjrl_npg)
    group.add_argument("--cg-iters", type=int, default=10,
                       help="conjugate-gradient iterations for the natural gradient (default: 10)")
    group.add_argument("--damping", type=float, default=1e-3,
                       help="Fisher damping added to the Fisher-vector product (default: 1e-3)")
    group.add_argument("--npg-step-size", type=float, default=1e-3,
                       help="step size of the natural-gradient actor update (default: 1e-3)")
    return parser


def _get_hyperparameter_search_config(parser: argparse.ArgumentParser):
    group = parser.add_argument_group("hyperparameter search parameter")
    group.add_argument("--search-terminating-steps", type=int, default=1e5,
                       help="Individual test execution step num, default 1e7")
    group.add_argument("--optimization-objective", type=str, default='top_50_percent_average_episode_rewards_mean',
                       help="The name of the result of the experiment  (default:'Top_50_percent_success_rate_mean, ")
    group.add_argument("--table-index", type=int, default=1, help="orthogonal table index")
    return parser


